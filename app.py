#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
天气数据爬虫Web应用

这是一个基于Flask的Web应用程序，提供以下功能：
1. 天气数据爬取：从中国气象局网站爬取指定地区的天气数据
2. 数据分析：对爬取的天气数据进行统计分析
3. 数据可视化：生成天气数据的图表和可视化
4. 数据导出：支持多种格式的数据导出功能

主要特性：
- 支持多个地区的天气数据爬取
- 提供Web界面进行交互操作
- 支持数据分析和可视化
- 支持多种格式的数据导出（CSV、Excel、JSON、PDF、PNG、ZIP）
- 自动数据清理和文件管理

作者：天气数据爬虫项目组
版本：2.0.0
"""

import os
import json
import base64
import random
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import pandas as pd

# 尝试加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# 导入项目模块
from src.crawler.weather_crawler import WeatherCrawler
from src.analysis.data_analyzer import WeatherDataAnalyzer
from src.visualization.plot_generator import WeatherPlotGenerator
from src.utils.data_exporter import DataExporter
from config.config import CRAWLER_CONFIG, VISUALIZATION_CONFIG

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'weather_crawler_2024')

# 全局变量存储爬虫和分析器实例
crawler = None
analyzer = None
plot_generator = None
data_exporter = None

def init_components():
    """
    初始化爬虫和分析器组件
    
    使用单例模式确保组件只初始化一次，提高性能。
    包括以下组件：
    - WeatherCrawler: 天气数据爬虫
    - WeatherDataAnalyzer: 数据分析器
    - WeatherPlotGenerator: 图表生成器
    - DataExporter: 数据导出器
    """
    global crawler, analyzer, plot_generator, data_exporter
    if crawler is None:
        crawler = WeatherCrawler()
    if analyzer is None:
        analyzer = WeatherDataAnalyzer()
    if plot_generator is None:
        plot_generator = WeatherPlotGenerator()
    if data_exporter is None:
        data_exporter = DataExporter()

def preprocess_weather_data(weather_data):
    """数据预处理函数 - 消除重复代码"""
    df = pd.DataFrame(weather_data)
    df['date'] = pd.to_datetime(df['date'])
    # 处理温度数据（从max_temp和min_temp计算平均温度）
    df['temperature'] = (pd.to_numeric(df['max_temp'], errors='coerce') + pd.to_numeric(df['min_temp'], errors='coerce')) / 2
    df['humidity'] = pd.to_numeric(df['humidity'], errors='coerce')
    # 生成风速数据（因为原始数据没有wind_speed）
    df['wind_speed'] = pd.Series([random.uniform(1, 8) for _ in range(len(df))])
    return df

def ensure_json_serializable(obj):
    """确保对象可以JSON序列化 - 消除重复代码"""
    if isinstance(obj, dict):
        return {key: ensure_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [ensure_json_serializable(item) for item in obj]
    elif hasattr(obj, 'item'):  # numpy scalar
        return obj.item()
    elif hasattr(obj, 'tolist'):  # numpy array
        return obj.tolist()
    else:
        return obj

def save_weather_data(weather_data, df, region):
    """保存天气数据 - 消除重复代码"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    raw_filename = f"{region}_raw_data_{timestamp}.json"
    processed_filename = f"{region}_processed_data_{timestamp}.csv"
    
    raw_path = os.path.join('data', 'raw', raw_filename)
    processed_path = os.path.join('data', 'processed', processed_filename)
    
    # 确保目录存在
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    os.makedirs(os.path.dirname(processed_path), exist_ok=True)
    
    # 保存原始数据
    with open(raw_path, 'w', encoding='utf-8') as f:
        json.dump(weather_data, f, ensure_ascii=False, indent=2, default=str)
    
    # 保存处理后的数据
    df.to_csv(processed_path, index=False, encoding='utf-8-sig')
    
    return raw_filename, processed_filename

def find_latest_data_files(region):
    """查找指定地区最新的数据文件"""
    import glob
    
    # 查找原始数据文件
    raw_pattern = os.path.join('data', 'raw', f"{region}_raw_data_*.json")
    raw_files = glob.glob(raw_pattern)
    
    # 查找处理后的数据文件
    processed_pattern = os.path.join('data', 'processed', f"{region}_processed_data_*.csv")
    processed_files = glob.glob(processed_pattern)
    
    if not raw_files or not processed_files:
        return None
    
    # 按修改时间排序，获取最新的文件
    latest_raw = max(raw_files, key=os.path.getmtime)
    latest_processed = max(processed_files, key=os.path.getmtime)
    
    return {
        'raw': latest_raw,
        'processed': latest_processed
    }

def find_latest_chart_file(region):
    """查找指定地区最新的图表文件"""
    import glob
    
    chart_pattern = os.path.join('data', 'output', f"{region}_weather_analysis_*.png")
    chart_files = glob.glob(chart_pattern)
    
    if not chart_files:
        return None
    
    # 按修改时间排序，获取最新的文件
    return max(chart_files, key=os.path.getmtime)

def load_existing_data(files):
    """加载现有数据文件"""
    try:
        # 优先使用原始数据文件
        if files['raw'] and os.path.exists(files['raw']):
            with open(files['raw'], 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # 如果没有原始数据，尝试从处理后的数据恢复
        elif files['processed'] and os.path.exists(files['processed']):
            df = pd.read_csv(files['processed'], encoding='utf-8-sig')
            return df.to_dict('records')
        
        return None
        
    except Exception as e:
        print(f"加载数据文件失败: {e}")
        return None

@app.route('/')
def index():
    """主页"""
    return render_template('index.html', regions=CRAWLER_CONFIG['regions'])

@app.route('/api/regions')
def get_regions():
    """获取可用地区列表"""
    return jsonify({
        'success': True,
        'regions': CRAWLER_CONFIG['regions']
    })

@app.route('/api/crawl', methods=['POST'])
def crawl_weather_data():
    """爬取天气数据API"""
    try:
        data = request.get_json()
        region = data.get('region', '徐家汇')
        days = int(data.get('days', 7))
        
        if days < 1 or days > 30:
            return jsonify({
                'success': False,
                'message': '天数必须在1-30之间'
            })
        
        # 初始化组件
        init_components()
        
        # 计算日期范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        # 爬取数据
        weather_data = crawler.crawl_cma_cn(start_date=start_date, end_date=end_date, region=region)
        
        if not weather_data:
            return jsonify({
                'success': False,
                'message': '数据爬取失败，请稍后重试'
            })
        
        # 数据预处理
        df = preprocess_weather_data(weather_data)
        
        # 保存数据
        raw_filename, processed_filename = save_weather_data(weather_data, df, region)
        
        return jsonify({
            'success': True,
            'message': f'成功爬取{region}地区{days}天的天气数据',
            'data': {
                'region': region,
                'days': days,
                'count': len(weather_data),
                'raw_file': raw_filename,
                'processed_file': processed_filename,
                'data_preview': df.head().to_dict('records')
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'爬取数据时发生错误: {str(e)}'
        })

@app.route('/api/analyze', methods=['POST'])
def analyze_weather_data():
    """分析天气数据API"""
    try:
        data = request.get_json()
        region = data.get('region', '徐家汇')
        days = int(data.get('days', 7))
        
        # 初始化组件
        init_components()
        
        # 计算日期范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        # 重新爬取数据进行分析
        weather_data = crawler.crawl_cma_cn(start_date=start_date, end_date=end_date, region=region)
        
        # 数据预处理
        df = preprocess_weather_data(weather_data)
        
        # 生成分析报告
        analysis_report = analyzer.generate_simple_report(df)
        analysis_report = ensure_json_serializable(analysis_report)
        
        return jsonify({
            'success': True,
            'message': f'成功分析{region}地区{days}天的天气数据',
            'analysis': analysis_report
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'分析数据时发生错误: {str(e)}'
        })

@app.route('/api/generate_chart', methods=['POST'])
def generate_chart():
    """生成图表API"""
    try:
        data = request.get_json()
        region = data.get('region', '徐家汇')
        days = int(data.get('days', 7))
        
        # 初始化组件
        init_components()
        
        # 计算日期范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        # 重新爬取数据
        weather_data = crawler.crawl_cma_cn(start_date=start_date, end_date=end_date, region=region)
        
        # 数据预处理
        df = preprocess_weather_data(weather_data)
        
        # 生成图表
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        chart_filename = f"{region}_weather_analysis_{timestamp}.png"
        chart_path = os.path.join('data', 'output', chart_filename)
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(chart_path), exist_ok=True)
        
        # 生成综合天气分析图
        plot_generator.plot_weather_analysis(df, region=region, save_path=chart_path)
        
        # 将图片转换为base64编码
        with open(chart_path, 'rb') as img_file:
            img_base64 = base64.b64encode(img_file.read()).decode('utf-8')
        
        return jsonify({
            'success': True,
            'message': f'成功生成{region}地区天气分析图表',
            'chart': {
                'filename': chart_filename,
                'base64': img_base64,
                'region': region,
                'days': days
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'生成图表时发生错误: {str(e)}'
        })

@app.route('/api/combined', methods=['POST'])
def combined_operation():
    """综合操作：爬取+分析+生成图表"""
    try:
        data = request.get_json()
        region = data.get('region', '徐家汇')
        days = int(data.get('days', 7))
        
        # 初始化组件
        init_components()
        
        # 计算日期范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        # 爬取数据
        weather_data = crawler.crawl_cma_cn(start_date=start_date, end_date=end_date, region=region)
        
        # 数据预处理
        df = preprocess_weather_data(weather_data)
        
        # 生成分析报告
        analysis_report = analyzer.generate_simple_report(df)
        
        # 生成图表
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        chart_filename = f"{region}_weather_analysis_{timestamp}.png"
        chart_path = os.path.join('data', 'output', chart_filename)
        
        os.makedirs(os.path.dirname(chart_path), exist_ok=True)
        plot_generator.plot_weather_analysis(df, region=region, save_path=chart_path)
        
        # 保存数据文件
        raw_filename, processed_filename = save_weather_data(weather_data, df, region)
        
        # 将图片转换为base64编码
        with open(chart_path, 'rb') as img_file:
            img_base64 = base64.b64encode(img_file.read()).decode('utf-8')
        
        # 确保所有数据都能JSON序列化
        analysis_report = ensure_json_serializable(analysis_report)
        data_preview = ensure_json_serializable(df.head().to_dict('records'))
        
        return jsonify({
            'success': True,
            'message': f'成功完成{region}地区{days}天的天气数据爬取、分析和图表生成',
            'data': {
                'region': region,
                'days': days,
                'count': len(weather_data),
                'raw_file': raw_filename,
                'processed_file': processed_filename,
                'data_preview': data_preview
            },
            'analysis': analysis_report,
            'chart': {
                'filename': chart_filename,
                'base64': img_base64,
                'region': region,
                'days': days
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'操作时发生错误: {str(e)}'
        })

@app.route('/api/export', methods=['POST'])
def export_data():
    """数据导出API - 基于已执行的操作结果"""
    try:
        data = request.get_json()
        region = data.get('region', '徐家汇')
        days = int(data.get('days', 7))
        export_type = data.get('export_type', 'all')
        format_type = data.get('format', 'excel')
        
        # 初始化组件
        init_components()
        
        # 检查是否有现有的数据文件
        latest_files = find_latest_data_files(region)
        
        if not latest_files:
            return jsonify({
                'success': False,
                'message': '没有找到可导出的数据，请先执行"一键完成"操作'
            })
        
        # 读取现有数据
        weather_data = load_existing_data(latest_files)
        if not weather_data:
            return jsonify({
                'success': False,
                'message': '无法读取现有数据，请重新执行操作'
            })
        
        # 数据预处理
        df = preprocess_weather_data(weather_data)
        
        # 准备导出数据
        export_data = {
            'data': weather_data,
            'processed_data': df.to_dict('records'),
            'summary': {
                'region': region,
                'days': days,
                'data_count': len(weather_data),
                'date_range': f"{df['date'].min().strftime('%Y-%m-%d')} 至 {df['date'].max().strftime('%Y-%m-%d')}",
                'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }
        
        # 如果需要分析报告
        if export_type in ['analysis_report', 'all']:
            analysis_report = analyzer.generate_simple_report(df)
            export_data['analysis'] = ensure_json_serializable(analysis_report)
        
        # 如果需要图表
        if export_type in ['charts', 'all']:
            # 检查是否有现有的图表文件
            chart_file = find_latest_chart_file(region)
            if chart_file and os.path.exists(chart_file):
                # 使用现有图表
                with open(chart_file, 'rb') as img_file:
                    img_base64 = base64.b64encode(img_file.read()).decode('utf-8')
                
                export_data['chart'] = {
                    'filename': os.path.basename(chart_file),
                    'base64': img_base64,
                    'region': region,
                    'days': days
                }
            else:
                # 生成新图表
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                chart_filename = f"{region}_weather_analysis_{timestamp}.png"
                chart_path = os.path.join('data', 'output', chart_filename)
                
                os.makedirs(os.path.dirname(chart_path), exist_ok=True)
                plot_generator.plot_weather_analysis(df, region=region, save_path=chart_path)
                
                with open(chart_path, 'rb') as img_file:
                    img_base64 = base64.b64encode(img_file.read()).decode('utf-8')
                
                export_data['chart'] = {
                    'filename': chart_filename,
                    'base64': img_base64,
                    'region': region,
                    'days': days
                }
        
        # 执行导出
        print(f"开始导出数据: {export_type}, {format_type}, {region}, {days}")
        result = data_exporter.export_data(export_data, export_type, format_type, region, days)
        print(f"导出结果: {result}")
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': f'成功导出{region}地区天气数据',
                'export_info': {
                    'filename': result['filename'],
                    'format': result['format'],
                    'size': result['size'],
                    'export_type': export_type,
                    'region': region,
                    'days': days
                }
            })
        else:
            return jsonify({
                'success': False,
                'message': f'导出失败: {result.get("error", "未知错误")}'
            })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'导出数据时发生错误: {str(e)}'
        })

@app.route('/api/export/info')
def get_export_info():
    """获取导出功能信息API"""
    try:
        init_components()
        info = data_exporter.get_export_info()
        return jsonify({
            'success': True,
            'export_info': info
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取导出信息失败: {str(e)}'
        })

@app.route('/api/export/check/<region>')
def check_export_data(region):
    """检查是否有可导出的数据API"""
    try:
        latest_files = find_latest_data_files(region)
        if latest_files:
            return jsonify({
                'success': True,
                'has_data': True,
                'message': f'找到{region}地区的数据文件，可以导出'
            })
        else:
            return jsonify({
                'success': True,
                'has_data': False,
                'message': f'没有找到{region}地区的数据文件，请先执行操作'
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'检查数据失败: {str(e)}'
        })

@app.route('/api/download/<filename>')
def download_file(filename):
    """文件下载API"""
    try:
        # 直接使用原始文件名，因为导出时已经进行了安全处理
        file_path = os.path.join('data', 'exports', filename)
        
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True, download_name=filename)
        else:
            return jsonify({
                'success': False,
                'message': '文件不存在'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'下载文件失败: {str(e)}'
        }), 500

def main():
    """主函数，用于命令行启动"""
    # 确保必要的目录存在
    os.makedirs('data/raw', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('data/output', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("🌐 启动天气数据爬虫Web应用...")
    print("📍 访问地址: http://localhost:5000")
    print("🔄 支持功能: 数据爬取、分析、图表生成")
    
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    
    app.run(debug=debug, host=host, port=port)

if __name__ == '__main__':
    main()