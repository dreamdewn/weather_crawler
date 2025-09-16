# -*- coding: utf-8 -*-
"""
数据解析模块
负责解析和清洗爬取的天气数据
"""

import pandas as pd
import numpy as np
import re
from typing import List, Dict, Optional, Tuple
import logging
import os
import sys

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.config import WEATHER_FIELDS, PROCESSED_DATA_DIR

class WeatherDataParser:
    """天气数据解析器"""
    
    def __init__(self):
        """初始化解析器"""
        self.logger = self._setup_logger()
        self.weather_mapping = self._init_weather_mapping()
        self.wind_mapping = self._init_wind_mapping()
        
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录器"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def _init_weather_mapping(self) -> Dict[str, str]:
        """初始化天气状况映射"""
        return {
            '晴': 'sunny',
            '多云': 'cloudy',
            '阴': 'overcast',
            '雨': 'rainy',
            '雪': 'snowy',
            '雾': 'foggy',
            '霾': 'hazy',
            '雷阵雨': 'thunderstorm',
            '小雨': 'light_rain',
            '中雨': 'moderate_rain',
            '大雨': 'heavy_rain',
            '暴雨': 'storm',
            '阵雨': 'shower',
            '毛毛雨': 'drizzle'
        }
    
    def _init_wind_mapping(self) -> Dict[str, str]:
        """初始化风向映射"""
        return {
            '北风': 'north',
            '南风': 'south',
            '东风': 'east',
            '西风': 'west',
            '东北风': 'northeast',
            '西北风': 'northwest',
            '东南风': 'southeast',
            '西南风': 'southwest',
            '无风': 'calm',
            '微风': 'light'
        }
    
    def parse_raw_data(self, raw_data: List[Dict]) -> pd.DataFrame:
        """解析原始数据为DataFrame"""
        self.logger.info("开始解析原始数据")
        
        # 转换为DataFrame
        df = pd.DataFrame(raw_data)
        
        if df.empty:
            self.logger.warning("原始数据为空")
            return df
        
        # 数据清洗和转换
        df = self._clean_data(df)
        df = self._convert_data_types(df)
        df = self._standardize_weather_conditions(df)
        df = self._standardize_wind_directions(df)
        df = self._add_derived_features(df)
        
        self.logger.info(f"数据解析完成，共处理 {len(df)} 条记录")
        return df
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗数据"""
        self.logger.info("开始清洗数据")
        
        # 删除完全重复的行
        initial_count = len(df)
        df = df.drop_duplicates()
        self.logger.info(f"删除重复行: {initial_count - len(df)} 条")
        
        # 处理日期
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df = df.dropna(subset=['date'])
        
        # 处理温度数据
        df['max_temp'] = pd.to_numeric(df['max_temp'], errors='coerce')
        df['min_temp'] = pd.to_numeric(df['min_temp'], errors='coerce')
        
        # 处理异常温度值
        df = self._handle_outlier_temperatures(df)
        
        # 处理天气状况
        df['weather'] = df['weather'].astype(str).str.strip()
        df['weather'] = df['weather'].replace('', np.nan)
        
        # 处理风向
        df['wind_direction'] = df['wind_direction'].astype(str).str.strip()
        df['wind_direction'] = df['wind_direction'].replace('', np.nan)
        
        self.logger.info(f"数据清洗完成，剩余 {len(df)} 条记录")
        return df
    
    def _handle_outlier_temperatures(self, df: pd.DataFrame) -> pd.DataFrame:
        """处理异常温度值"""
        # 上海地区合理的温度范围
        temp_min, temp_max = -15, 45
        
        # 标记异常值
        outlier_mask = (
            (df['max_temp'] < temp_min) | (df['max_temp'] > temp_max) |
            (df['min_temp'] < temp_min) | (df['min_temp'] > temp_max) |
            (df['max_temp'] < df['min_temp'])
        )
        
        outlier_count = outlier_mask.sum()
        if outlier_count > 0:
            self.logger.warning(f"发现 {outlier_count} 个异常温度值")
            # 将异常值设为NaN
            df.loc[outlier_mask, ['max_temp', 'min_temp']] = np.nan
        
        return df
    
    def _convert_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """转换数据类型"""
        # 确保日期为datetime类型
        df['date'] = pd.to_datetime(df['date'])
        
        # 确保数值列为float类型
        numeric_columns = ['max_temp', 'min_temp']
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 确保字符串列为object类型
        string_columns = ['weather', 'wind_direction']
        for col in string_columns:
            df[col] = df[col].astype('object')
        
        return df
    
    def _standardize_weather_conditions(self, df: pd.DataFrame) -> pd.DataFrame:
        """标准化天气状况"""
        def map_weather(weather_str):
            if pd.isna(weather_str):
                return np.nan
            
            weather_str = str(weather_str).strip()
            
            # 查找匹配的天气状况
            for chinese, english in self.weather_mapping.items():
                if chinese in weather_str:
                    return english
            
            # 如果没有匹配，返回原始值
            return weather_str
        
        df['weather_standardized'] = df['weather'].apply(map_weather)
        return df
    
    def _standardize_wind_directions(self, df: pd.DataFrame) -> pd.DataFrame:
        """标准化风向"""
        def map_wind(wind_str):
            if pd.isna(wind_str):
                return np.nan
            
            wind_str = str(wind_str).strip()
            
            # 查找匹配的风向
            for chinese, english in self.wind_mapping.items():
                if chinese in wind_str:
                    return english
            
            # 如果没有匹配，返回原始值
            return wind_str
        
        df['wind_direction_standardized'] = df['wind_direction'].apply(map_wind)
        return df
    
    def _add_derived_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """添加衍生特征"""
        # 计算温差
        df['temp_range'] = df['max_temp'] - df['min_temp']
        
        # 计算平均温度
        df['avg_temp'] = (df['max_temp'] + df['min_temp']) / 2
        
        # 添加时间特征
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['weekday'] = df['date'].dt.weekday
        df['season'] = df['month'].apply(self._get_season)
        
        # 添加天气类型分类
        df['weather_type'] = df['weather_standardized'].apply(self._classify_weather_type)
        
        return df
    
    def _get_season(self, month: int) -> str:
        """根据月份获取季节"""
        if month in [12, 1, 2]:
            return 'winter'
        elif month in [3, 4, 5]:
            return 'spring'
        elif month in [6, 7, 8]:
            return 'summer'
        else:
            return 'autumn'
    
    def _classify_weather_type(self, weather: str) -> str:
        """分类天气类型"""
        if pd.isna(weather):
            return 'unknown'
        
        weather = str(weather).lower()
        
        if any(word in weather for word in ['sunny', '晴']):
            return 'sunny'
        elif any(word in weather for word in ['cloudy', '多云']):
            return 'cloudy'
        elif any(word in weather for word in ['rain', '雨']):
            return 'rainy'
        elif any(word in weather for word in ['snow', '雪']):
            return 'snowy'
        elif any(word in weather for word in ['fog', '雾']):
            return 'foggy'
        else:
            return 'other'
    
    def save_processed_data(self, df: pd.DataFrame, filename: str = None) -> str:
        """保存处理后的数据"""
        if filename is None:
            timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
            filename = f"processed_weather_data_{timestamp}.csv"
        
        filepath = os.path.join(PROCESSED_DATA_DIR, filename)
        
        # 保存为CSV
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        
        # 同时保存为Excel格式
        excel_filepath = filepath.replace('.csv', '.xlsx')
        df.to_excel(excel_filepath, index=False)
        
        self.logger.info(f"处理后的数据已保存到: {filepath}")
        self.logger.info(f"Excel格式数据已保存到: {excel_filepath}")
        
        return filepath
    
    def load_processed_data(self, filepath: str) -> pd.DataFrame:
        """加载处理后的数据"""
        if filepath.endswith('.csv'):
            df = pd.read_csv(filepath, encoding='utf-8-sig')
        elif filepath.endswith('.xlsx'):
            df = pd.read_excel(filepath)
        else:
            raise ValueError("不支持的文件格式")
        
        # 确保日期列为datetime类型
        df['date'] = pd.to_datetime(df['date'])
        
        self.logger.info(f"成功加载数据: {len(df)} 条记录")
        return df
    
    def get_data_summary(self, df: pd.DataFrame) -> Dict:
        """获取数据摘要"""
        summary = {
            'total_records': len(df),
            'date_range': {
                'start': df['date'].min().strftime('%Y-%m-%d'),
                'end': df['date'].max().strftime('%Y-%m-%d')
            },
            'missing_values': df.isnull().sum().to_dict(),
            'temperature_stats': {
                'max_temp': {
                    'mean': df['max_temp'].mean(),
                    'std': df['max_temp'].std(),
                    'min': df['max_temp'].min(),
                    'max': df['max_temp'].max()
                },
                'min_temp': {
                    'mean': df['min_temp'].mean(),
                    'std': df['min_temp'].std(),
                    'min': df['min_temp'].min(),
                    'max': df['min_temp'].max()
                }
            },
            'weather_distribution': df['weather_standardized'].value_counts().to_dict(),
            'wind_distribution': df['wind_direction_standardized'].value_counts().to_dict()
        }
        
        return summary
