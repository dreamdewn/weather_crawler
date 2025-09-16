# -*- coding: utf-8 -*-
"""
数据导出工具模块

这个模块提供了完整的数据导出功能，支持多种格式和类型的数据导出。

主要功能：
1. 支持多种导出格式：CSV、Excel、JSON、PDF、PNG、ZIP
2. 支持多种导出类型：原始数据、处理后数据、分析报告、图表、摘要、完整数据包
3. 智能验证：确保导出类型和格式的组合是有效的
4. 文件管理：自动处理文件名、路径和编码问题

导出类型和格式对应关系：
- 原始数据/处理后数据: CSV, Excel, JSON, ZIP
- 分析报告/数据摘要/完整数据包: Excel, JSON, PDF, ZIP
- 图表: PNG, PDF, ZIP

作者：天气数据爬虫项目组
版本：2.0.0
"""

import os
import json
import zipfile
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
from io import BytesIO
import base64


class DataExporter:
    """数据导出器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.supported_formats = ['csv', 'excel', 'json', 'png', 'zip']
        self.supported_types = ['raw_data', 'processed_data', 'analysis_report', 'charts', 'summary', 'all']
        
        # 定义导出类型和格式的对应关系
        self.type_format_mapping = {
            'raw_data': ['csv', 'excel', 'json', 'zip'],
            'processed_data': ['csv', 'excel', 'json', 'zip'],
            'analysis_report': ['excel', 'json', 'zip'],
            'charts': ['png', 'zip'],
            'summary': ['excel', 'json', 'zip'],
            'all': ['excel', 'json', 'zip']
        }
    
    def validate_export_combination(self, export_type: str, format_type: str) -> Dict[str, Any]:
        """
        验证导出类型和格式的组合是否有效
        
        Args:
            export_type: 导出类型
            format_type: 导出格式
            
        Returns:
            验证结果
        """
        if export_type not in self.supported_types:
            return {
                'valid': False,
                'error': f'不支持的导出类型: {export_type}'
            }
        
        if format_type not in self.supported_formats:
            return {
                'valid': False,
                'error': f'不支持的导出格式: {format_type}'
            }
        
        if format_type not in self.type_format_mapping.get(export_type, []):
            return {
                'valid': False,
                'error': f'导出类型"{export_type}"不支持"{format_type}"格式。支持的格式: {", ".join(self.type_format_mapping[export_type])}'
            }
        
        return {'valid': True}
    
    def get_available_formats(self, export_type: str) -> List[str]:
        """
        获取指定导出类型支持的格式列表
        
        Args:
            export_type: 导出类型
            
        Returns:
            支持的格式列表
        """
        return self.type_format_mapping.get(export_type, [])
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        清理文件名，移除或替换不安全的字符
        
        Args:
            filename: 原始文件名
            
        Returns:
            清理后的安全文件名
        """
        import re
        
        # 中文字符映射
        chinese_mapping = {
            '徐家汇': 'Xujiahui',
            '金山': 'Jinshan',
            '北京': 'Beijing',
            '上海': 'Shanghai',
            '广州': 'Guangzhou',
            '深圳': 'Shenzhen',
            '杭州': 'Hangzhou',
            '南京': 'Nanjing',
            '武汉': 'Wuhan',
            '成都': 'Chengdu',
            '西安': 'Xian',
            '重庆': 'Chongqing',
            '天津': 'Tianjin',
            '苏州': 'Suzhou',
            '青岛': 'Qingdao',
            '长沙': 'Changsha',
            '大连': 'Dalian',
            '厦门': 'Xiamen',
            '无锡': 'Wuxi',
            '福州': 'Fuzhou',
            '济南': 'Jinan',
            '宁波': 'Ningbo',
            '温州': 'Wenzhou',
            '长春': 'Changchun',
            '石家庄': 'Shijiazhuang',
            '常州': 'Changzhou',
            '昆明': 'Kunming',
            '南昌': 'Nanchang',
            '贵阳': 'Guiyang',
            '太原': 'Taiyuan',
            '兰州': 'Lanzhou',
            '海口': 'Haikou',
            '银川': 'Yinchuan',
            '西宁': 'Xining',
            '呼和浩特': 'Hohhot',
            '乌鲁木齐': 'Urumqi',
            '拉萨': 'Lhasa'
        }
        
        # 替换中文字符
        for chinese, english in chinese_mapping.items():
            filename = filename.replace(chinese, english)
        
        # 移除或替换其他不安全字符
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filename = re.sub(r'[^\w\-_\.]', '_', filename)
        
        # 限制长度
        if len(filename) > 100:
            filename = filename[:100]
        
        return filename
    
    def export_data(self, data: Dict[str, Any], export_type: str, 
                   format_type: str, region: str, days: int) -> Dict[str, Any]:
        """
        导出数据
        
        Args:
            data: 要导出的数据
            export_type: 导出类型
            format_type: 导出格式
            region: 地区名称
            days: 天数
            
        Returns:
            导出结果信息
        """
        try:
            # 验证导出类型和格式的组合
            validation = self.validate_export_combination(export_type, format_type)
            if not validation['valid']:
                return {
                    'success': False,
                    'error': validation['error']
                }
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            # 处理中文字符，避免文件名问题
            safe_region = self._sanitize_filename(region)
            filename = f"{safe_region}_weather_{export_type}_{timestamp}"
            
            if format_type == 'csv':
                return self._export_csv(data, filename, export_type)
            elif format_type == 'excel':
                return self._export_excel(data, filename, export_type)
            elif format_type == 'json':
                return self._export_json(data, filename, export_type)
            elif format_type == 'png':
                return self._export_png(data, filename, export_type)
            elif format_type == 'zip':
                return self._export_zip(data, filename, export_type, region, days)
            else:
                raise ValueError(f"不支持的导出格式: {format_type}")
                
        except Exception as e:
            self.logger.error(f"数据导出失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _export_csv(self, data: Dict[str, Any], filename: str, export_type: str) -> Dict[str, Any]:
        """导出CSV格式"""
        try:
            if export_type in ['raw_data', 'processed_data', 'all'] and 'data' in data:
                df = pd.DataFrame(data['data'])
                csv_path = f"data/exports/{filename}.csv"
                os.makedirs(os.path.dirname(csv_path), exist_ok=True)
                df.to_csv(csv_path, index=False, encoding='utf-8-sig')
                
                return {
                    'success': True,
                    'filename': f"{filename}.csv",
                    'path': csv_path,
                    'size': os.path.getsize(csv_path),
                    'format': 'csv'
                }
            else:
                raise ValueError(f"CSV格式不支持导出类型: {export_type}")
                
        except Exception as e:
            self.logger.error(f"CSV导出失败: {e}")
            return {'success': False, 'error': str(e)}
    
    def _export_excel(self, data: Dict[str, Any], filename: str, export_type: str) -> Dict[str, Any]:
        """导出Excel格式"""
        try:
            excel_path = f"data/exports/{filename}.xlsx"
            os.makedirs(os.path.dirname(excel_path), exist_ok=True)
            
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                if export_type in ['raw_data', 'processed_data'] and 'data' in data:
                    df = pd.DataFrame(data['data'])
                    df.to_excel(writer, sheet_name='天气数据', index=False)
                
                if export_type in ['analysis_report', 'all'] and 'analysis' in data:
                    # 将分析报告转换为DataFrame
                    analysis_data = self._analysis_to_dataframe(data['analysis'])
                    analysis_data.to_excel(writer, sheet_name='分析报告', index=False)
                
                if export_type in ['summary', 'all'] and 'summary' in data:
                    summary_data = self._summary_to_dataframe(data['summary'])
                    summary_data.to_excel(writer, sheet_name='数据摘要', index=False)
            
            return {
                'success': True,
                'filename': f"{filename}.xlsx",
                'path': excel_path,
                'size': os.path.getsize(excel_path),
                'format': 'excel'
            }
            
        except Exception as e:
            self.logger.error(f"Excel导出失败: {e}")
            return {'success': False, 'error': str(e)}
    
    def _export_json(self, data: Dict[str, Any], filename: str, export_type: str) -> Dict[str, Any]:
        """导出JSON格式"""
        try:
            json_path = f"data/exports/{filename}.json"
            os.makedirs(os.path.dirname(json_path), exist_ok=True)
            
            # 确保数据可以JSON序列化
            export_data = self._ensure_json_serializable(data)
            
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)
            
            return {
                'success': True,
                'filename': f"{filename}.json",
                'path': json_path,
                'size': os.path.getsize(json_path),
                'format': 'json'
            }
            
        except Exception as e:
            self.logger.error(f"JSON导出失败: {e}")
            return {'success': False, 'error': str(e)}
    
    
    def _export_png(self, data: Dict[str, Any], filename: str, export_type: str) -> Dict[str, Any]:
        """导出PNG格式（图表）"""
        try:
            if 'chart' in data and 'base64' in data['chart']:
                # 从base64解码图片
                img_data = base64.b64decode(data['chart']['base64'])
                png_path = f"data/exports/{filename}.png"
                os.makedirs(os.path.dirname(png_path), exist_ok=True)
                
                with open(png_path, 'wb') as f:
                    f.write(img_data)
                
                return {
                    'success': True,
                    'filename': f"{filename}.png",
                    'path': png_path,
                    'size': os.path.getsize(png_path),
                    'format': 'png'
                }
            else:
                raise ValueError("没有可导出的图表数据")
                
        except Exception as e:
            self.logger.error(f"PNG导出失败: {e}")
            return {'success': False, 'error': str(e)}
    
    def _export_zip(self, data: Dict[str, Any], filename: str, export_type: str, 
                   region: str, days: int) -> Dict[str, Any]:
        """导出ZIP压缩包"""
        try:
            zip_path = f"data/exports/{filename}.zip"
            os.makedirs(os.path.dirname(zip_path), exist_ok=True)
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # 添加数据文件
                if 'data' in data:
                    csv_data = pd.DataFrame(data['data']).to_csv(index=False, encoding='utf-8-sig')
                    zipf.writestr(f"{region}_weather_data.csv", csv_data)
                
                # 添加分析报告
                if 'analysis' in data:
                    analysis_json = json.dumps(data['analysis'], ensure_ascii=False, indent=2, default=str)
                    zipf.writestr(f"{region}_analysis_report.json", analysis_json)
                
                # 添加图表
                if 'chart' in data and 'base64' in data['chart']:
                    img_data = base64.b64decode(data['chart']['base64'])
                    zipf.writestr(f"{region}_weather_chart.png", img_data)
                
                # 添加README文件
                readme_content = f"""
{region}地区天气数据导出包
========================

数据天数: {days}天
导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

文件说明:
- {region}_weather_data.csv: 天气数据
- {region}_analysis_report.json: 分析报告
- {region}_weather_chart.png: 可视化图表

使用说明:
1. 解压此文件到任意目录
2. 使用Excel或其他工具打开CSV文件查看数据
3. 使用图片查看器打开PNG文件查看图表
4. 使用文本编辑器打开JSON文件查看分析报告
"""
                zipf.writestr("README.txt", readme_content.encode('utf-8'))
            
            return {
                'success': True,
                'filename': f"{filename}.zip",
                'path': zip_path,
                'size': os.path.getsize(zip_path),
                'format': 'zip'
            }
            
        except Exception as e:
            self.logger.error(f"ZIP导出失败: {e}")
            return {'success': False, 'error': str(e)}
    
    def _analysis_to_dataframe(self, analysis: Dict[str, Any]) -> pd.DataFrame:
        """将分析结果转换为DataFrame"""
        rows = []
        for key, value in analysis.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    rows.append({
                        '分析类型': key,
                        '指标': sub_key,
                        '数值': str(sub_value)
                    })
            else:
                rows.append({
                    '分析类型': key,
                    '指标': '值',
                    '数值': str(value)
                })
        return pd.DataFrame(rows)
    
    def _summary_to_dataframe(self, summary: Dict[str, Any]) -> pd.DataFrame:
        """将摘要转换为DataFrame"""
        rows = []
        for key, value in summary.items():
            rows.append({
                '项目': key,
                '值': str(value)
            })
        return pd.DataFrame(rows)
    
    def _ensure_json_serializable(self, obj):
        """确保对象可以JSON序列化"""
        if isinstance(obj, dict):
            return {key: self._ensure_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._ensure_json_serializable(item) for item in obj]
        elif hasattr(obj, 'item'):  # numpy scalar
            return obj.item()
        elif hasattr(obj, 'tolist'):  # numpy array
            return obj.tolist()
        else:
            return obj
    
    
    def get_export_info(self) -> Dict[str, Any]:
        """获取导出功能信息"""
        return {
            'supported_formats': self.supported_formats,
            'supported_types': self.supported_types,
            'type_format_mapping': self.type_format_mapping,
            'format_descriptions': {
                'csv': 'CSV表格文件，适合Excel打开',
                'excel': 'Excel工作簿，包含多个工作表',
                'json': 'JSON数据文件，适合程序处理',
                'png': '图表图片文件，适合展示',
                'zip': '压缩包文件，包含所有数据'
            },
            'type_descriptions': {
                'raw_data': '原始爬取的天气数据',
                'processed_data': '处理后的结构化数据',
                'analysis_report': '数据分析报告',
                'charts': '可视化图表',
                'summary': '数据摘要信息',
                'all': '完整数据包（包含所有内容）'
            }
        }
