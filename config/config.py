# -*- coding: utf-8 -*-
"""
配置文件
包含爬虫、数据处理和可视化的相关配置
"""

import os
from datetime import datetime, timedelta

# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据存储路径
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
OUTPUT_DIR = os.path.join(DATA_DIR, 'output')

# 创建目录
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, OUTPUT_DIR]:
    os.makedirs(directory, exist_ok=True)

# 爬虫配置
CRAWLER_CONFIG = {
    # 请求头配置
    'headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    },
    
    # 请求间隔（秒）
    'request_delay': 1,
    
    # 重试次数
    'max_retries': 3,
    
    # 超时时间（秒）
    'timeout': 30,
    
    # 城市配置
    'city': '上海市',
    'city_code': '101020100',
    
    # 上海市各地区配置
    'regions': {
        '徐家汇': {
            'name': '徐家汇',
            'code': '54511',
            'description': '市中心区域'
        },
        '浦东': {
            'name': '浦东',
            'code': '54512',
            'description': '浦东新区'
        },
        '嘉定': {
            'name': '嘉定',
            'code': '54513',
            'description': '嘉定区'
        },
        '宝山': {
            'name': '宝山',
            'code': '54514',
            'description': '宝山区'
        },
        '闵行': {
            'name': '闵行',
            'code': '54515',
            'description': '闵行区'
        },
        '松江': {
            'name': '松江',
            'code': '54516',
            'description': '松江区'
        },
        '青浦': {
            'name': '青浦',
            'code': '54517',
            'description': '青浦区'
        },
        '奉贤': {
            'name': '奉贤',
            'code': '54518',
            'description': '奉贤区'
        },
        '金山': {
            'name': '金山',
            'code': '54519',
            'description': '金山区'
        },
        '崇明': {
            'name': '崇明',
            'code': '54520',
            'description': '崇明区'
        }
    },
    
    # 数据源配置
    'data_sources': {
        'weather_com_cn': {
            'base_url': 'http://www.weather.com.cn',
            'history_url': 'http://www.weather.com.cn/weather/{date}.shtml',
            'enabled': False
        },
        'tianqi': {
            'base_url': 'https://www.tianqi.com',
            'history_url': 'https://www.tianqi.com/shanghai/{date}/',
            'enabled': False
        },
        'cma_cn': {
            'base_url': 'https://weather.cma.cn',
            'current_url': 'https://weather.cma.cn/web/weather/54511.html',
            'forecast_url': 'https://weather.cma.cn/web/weather/54511.html',
            'history_url': 'https://weather.cma.cn/web/weather/54511.html',
            'station_name': '徐家汇',
            'station_code': '54511',
            'enabled': True
        }
    }
}

# 数据字段配置
WEATHER_FIELDS = {
    'date': '日期',
    'max_temp': '最高温度',
    'min_temp': '最低温度',
    'weather': '天气',
    'wind_direction': '风向',
    'wind_speed': '风速',
    'humidity': '湿度',
    'pressure': '气压',
    'visibility': '能见度',
    'aqi': '空气质量指数'
}

# 数据质量检查配置
QUALITY_CONFIG = {
    # 温度范围检查
    'temp_range': {
        'min_temp': -20,
        'max_temp': 50
    },
    
    # 湿度范围检查
    'humidity_range': {
        'min': 0,
        'max': 100
    },
    
    # 气压范围检查
    'pressure_range': {
        'min': 800,
        'max': 1100
    },
    
    # 缺失值阈值
    'missing_threshold': 0.1,  # 10%
    
    # 异常值检测方法
    'outlier_method': 'iqr'  # iqr, zscore
}

# 可视化配置
VISUALIZATION_CONFIG = {
    'figure_size': (12, 8),
    'dpi': 300,
    'style': 'seaborn-v0_8',
    'colors': {
        'primary': '#1f77b4',
        'secondary': '#ff7f0e',
        'success': '#2ca02c',
        'warning': '#d62728',
        'info': '#9467bd'
    },
    'font_family': ['SimHei', 'Microsoft YaHei', 'DejaVu Sans', 'Arial Unicode MS', 'sans-serif'],  # 支持中文显示
    'font_size': 12
}

# 分析配置
ANALYSIS_CONFIG = {
    # 时间范围
    'time_range': {
        'start_date': datetime.now() - timedelta(days=365),
        'end_date': datetime.now()
    },
    
    # 季节性分析
    'seasons': {
        'spring': [3, 4, 5],
        'summer': [6, 7, 8],
        'autumn': [9, 10, 11],
        'winter': [12, 1, 2]
    },
    
    # 统计指标
    'statistics': [
        'mean', 'median', 'std', 'min', 'max', 
        'quantile_25', 'quantile_75', 'skewness', 'kurtosis'
    ]
}

# 日志配置
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': os.path.join(PROJECT_ROOT, 'weather_crawler.log')
}
