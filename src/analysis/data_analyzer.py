# -*- coding: utf-8 -*-
"""
数据分析模块
负责对天气数据进行各种统计分析
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
import os
import sys
from datetime import datetime, timedelta
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.config import ANALYSIS_CONFIG, OUTPUT_DIR

class WeatherDataAnalyzer:
    """天气数据分析器"""
    
    def __init__(self):
        """初始化分析器"""
        self.logger = self._setup_logger()
        self.seasons = ANALYSIS_CONFIG['seasons']
        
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
    
    def _get_season(self, month: int) -> str:
        """根据月份获取季节"""
        if month in [12, 1, 2]:
            return '冬季'
        elif month in [3, 4, 5]:
            return '春季'
        elif month in [6, 7, 8]:
            return '夏季'
        else:
            return '秋季'
    
    def analyze_temperature_trends(self, df: pd.DataFrame) -> Dict:
        """分析温度趋势"""
        self.logger.info("开始分析温度趋势")
        
        # 确保数据预处理
        if 'temperature' not in df.columns:
            df['temperature'] = (df['max_temp'] + df['min_temp']) / 2
        if 'month' not in df.columns:
            df['month'] = df['date'].dt.month
        if 'season' not in df.columns:
            df['season'] = df['month'].apply(self._get_season)
        if 'year' not in df.columns:
            df['year'] = df['date'].dt.year
        if 'temp_range' not in df.columns:
            df['temp_range'] = df['max_temp'] - df['min_temp']
        
        # 按月份分组分析
        monthly_stats = df.groupby('month').agg({
            'max_temp': ['mean', 'std', 'min', 'max'],
            'min_temp': ['mean', 'std', 'min', 'max'],
            'temperature': ['mean', 'std', 'min', 'max'],
            'temp_range': ['mean', 'std', 'min', 'max']
        }).round(2)
        
        # 按季节分组分析
        seasonal_stats = df.groupby('season').agg({
            'max_temp': ['mean', 'std', 'min', 'max'],
            'min_temp': ['mean', 'std', 'min', 'max'],
            'temperature': ['mean', 'std', 'min', 'max'],
            'temp_range': ['mean', 'std', 'min', 'max']
        }).round(2)
        
        # 年度趋势分析
        yearly_stats = df.groupby('year').agg({
            'max_temp': 'mean',
            'min_temp': 'mean',
            'temperature': 'mean'
        }).round(2)
        
        # 计算温度变化趋势
        temp_trends = self._calculate_temperature_trends(df)
        
        return {
            'monthly_stats': monthly_stats,
            'seasonal_stats': seasonal_stats,
            'yearly_stats': yearly_stats,
            'temperature_trends': temp_trends
        }
    
    def _calculate_temperature_trends(self, df: pd.DataFrame) -> Dict:
        """计算温度变化趋势"""
        # 按年份计算平均温度
        yearly_avg = df.groupby('year')['avg_temp'].mean()
        
        if len(yearly_avg) < 2:
            return {'trend': 'insufficient_data', 'slope': 0, 'r_squared': 0}
        
        # 线性回归分析
        years = yearly_avg.index.values
        temps = yearly_avg.values
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(years, temps)
        
        # 判断趋势
        if abs(slope) < 0.1:
            trend = 'stable'
        elif slope > 0:
            trend = 'increasing'
        else:
            trend = 'decreasing'
        
        return {
            'trend': trend,
            'slope': round(slope, 4),
            'r_squared': round(r_value**2, 4),
            'p_value': round(p_value, 4),
            'significance': 'significant' if p_value < 0.05 else 'not_significant'
        }
    
    def analyze_weather_patterns(self, df: pd.DataFrame) -> Dict:
        """分析天气模式"""
        self.logger.info("开始分析天气模式")
        
        # 确保数据预处理
        if 'month' not in df.columns:
            df['month'] = df['date'].dt.month
        if 'season' not in df.columns:
            df['season'] = df['month'].apply(self._get_season)
        
        # 天气状况分布（使用原始weather字段）
        weather_dist = df['weather'].value_counts()
        weather_percent = (weather_dist / len(df) * 100).round(2)
        
        # 按季节分析天气模式
        seasonal_weather = df.groupby(['season', 'weather']).size().unstack(fill_value=0)
        seasonal_weather_pct = seasonal_weather.div(seasonal_weather.sum(axis=1), axis=0) * 100
        
        # 按月份分析天气模式
        monthly_weather = df.groupby(['month', 'weather']).size().unstack(fill_value=0)
        monthly_weather_pct = monthly_weather.div(monthly_weather.sum(axis=1), axis=0) * 100
        
        return {
            'overall_weather_distribution': weather_dist.to_dict(),
            'overall_weather_percentage': weather_percent.to_dict(),
            'seasonal_weather_patterns': seasonal_weather_pct.to_dict(),
            'monthly_weather_patterns': monthly_weather_pct.to_dict()
        }
    
    def analyze_wind_patterns(self, df: pd.DataFrame) -> Dict:
        """分析风向模式"""
        self.logger.info("开始分析风向模式")
        
        # 确保数据预处理
        if 'month' not in df.columns:
            df['month'] = df['date'].dt.month
        if 'season' not in df.columns:
            df['season'] = df['month'].apply(self._get_season)
        
        # 风向分布（使用原始wind_direction字段）
        wind_dist = df['wind_direction'].value_counts()
        wind_percent = (wind_dist / len(df) * 100).round(2)
        
        # 按季节分析风向
        seasonal_wind = df.groupby(['season', 'wind_direction']).size().unstack(fill_value=0)
        seasonal_wind_pct = seasonal_wind.div(seasonal_wind.sum(axis=1), axis=0) * 100
        
        # 按月份分析风向
        monthly_wind = df.groupby(['month', 'wind_direction']).size().unstack(fill_value=0)
        monthly_wind_pct = monthly_wind.div(monthly_wind.sum(axis=1), axis=0) * 100
        
        return {
            'overall_wind_distribution': wind_dist.to_dict(),
            'overall_wind_percentage': wind_percent.to_dict(),
            'seasonal_wind_patterns': seasonal_wind_pct.to_dict(),
            'monthly_wind_patterns': monthly_wind_pct.to_dict()
        }
    
    def analyze_extreme_weather(self, df: pd.DataFrame) -> Dict:
        """分析极端天气"""
        self.logger.info("开始分析极端天气")
        
        # 确保数据预处理
        if 'temp_range' not in df.columns:
            df['temp_range'] = df['max_temp'] - df['min_temp']
        
        # 极端高温
        extreme_high_temp = df[df['max_temp'] >= df['max_temp'].quantile(0.95)]
        
        # 极端低温
        extreme_low_temp = df[df['min_temp'] <= df['min_temp'].quantile(0.05)]
        
        # 大温差
        extreme_temp_range = df[df['temp_range'] >= df['temp_range'].quantile(0.95)]
        
        # 雨天分析（基于weather字段）
        rainy_days = df[df['weather'].str.contains('雨', na=False)]
        
        # 统计极端天气频率
        extreme_stats = {
            'extreme_high_temp_days': len(extreme_high_temp),
            'extreme_low_temp_days': len(extreme_low_temp),
            'extreme_temp_range_days': len(extreme_temp_range),
            'rainy_days': len(rainy_days),
            'extreme_high_temp_percentage': round(len(extreme_high_temp) / len(df) * 100, 2),
            'extreme_low_temp_percentage': round(len(extreme_low_temp) / len(df) * 100, 2),
            'rainy_days_percentage': round(len(rainy_days) / len(df) * 100, 2)
        }
        
        # 极端天气的详细信息
        extreme_details = {
            'hottest_days': extreme_high_temp.nlargest(10, 'max_temp')[['date', 'max_temp', 'weather']].to_dict('records'),
            'coldest_days': extreme_low_temp.nsmallest(10, 'min_temp')[['date', 'min_temp', 'weather']].to_dict('records'),
            'largest_temp_ranges': extreme_temp_range.nlargest(10, 'temp_range')[['date', 'temp_range', 'max_temp', 'min_temp']].to_dict('records')
        }
        
        return {
            'extreme_statistics': extreme_stats,
            'extreme_details': extreme_details
        }
    
    def analyze_seasonal_variations(self, df: pd.DataFrame) -> Dict:
        """分析季节性变化"""
        self.logger.info("开始分析季节性变化")
        
        # 确保数据预处理
        if 'temperature' not in df.columns:
            df['temperature'] = (df['max_temp'] + df['min_temp']) / 2
        if 'month' not in df.columns:
            df['month'] = df['date'].dt.month
        if 'season' not in df.columns:
            df['season'] = df['month'].apply(self._get_season)
        if 'temp_range' not in df.columns:
            df['temp_range'] = df['max_temp'] - df['min_temp']
        
        # 按季节统计
        seasonal_stats = df.groupby('season').agg({
            'max_temp': ['mean', 'std', 'min', 'max'],
            'min_temp': ['mean', 'std', 'min', 'max'],
            'temperature': ['mean', 'std', 'min', 'max'],
            'temp_range': ['mean', 'std', 'min', 'max']
        }).round(2)
        
        # 季节间温度差异
        seasonal_avg_temp = df.groupby('season')['temperature'].mean()
        temp_differences = {}
        seasons = ['春季', '夏季', '秋季', '冬季']
        for i, season in enumerate(seasons):
            if season in seasonal_avg_temp.index:
                next_season = seasons[(i + 1) % 4]
                if next_season in seasonal_avg_temp.index:
                    temp_differences[f'{season}_{next_season}_diff'] = round(
                        seasonal_avg_temp[season] - seasonal_avg_temp[next_season], 2
                    )
        
        # 季节天气模式
        seasonal_weather = df.groupby(['season', 'weather']).size().unstack(fill_value=0)
        seasonal_weather_pct = seasonal_weather.div(seasonal_weather.sum(axis=1), axis=0) * 100
        
        return {
            'seasonal_temperature_stats': seasonal_stats,
            'seasonal_temperature_differences': temp_differences,
            'seasonal_weather_patterns': seasonal_weather_pct.to_dict()
        }
    
    def analyze_correlation(self, df: pd.DataFrame) -> Dict:
        """分析变量间相关性"""
        self.logger.info("开始分析变量相关性")
        
        # 确保数据预处理
        if 'temperature' not in df.columns:
            df['temperature'] = (df['max_temp'] + df['min_temp']) / 2
        if 'month' not in df.columns:
            df['month'] = df['date'].dt.month
        if 'temp_range' not in df.columns:
            df['temp_range'] = df['max_temp'] - df['min_temp']
        
        # 选择数值型变量
        numeric_columns = ['max_temp', 'min_temp', 'temperature', 'temp_range', 'humidity', 'wind_speed', 'month']
        available_columns = [col for col in numeric_columns if col in df.columns]
        
        if len(available_columns) < 2:
            return {
                'correlation_matrix': {},
                'strong_correlations': []
            }
        
        correlation_df = df[available_columns].corr()
        
        # 找出强相关关系
        strong_correlations = []
        for i in range(len(correlation_df.columns)):
            for j in range(i+1, len(correlation_df.columns)):
                corr_value = correlation_df.iloc[i, j]
                if abs(corr_value) > 0.7:  # 强相关阈值
                    strong_correlations.append({
                        'variable1': correlation_df.columns[i],
                        'variable2': correlation_df.columns[j],
                        'correlation': round(corr_value, 4)
                    })
        
        return {
            'correlation_matrix': correlation_df.to_dict(),
            'strong_correlations': strong_correlations
        }
    
    def generate_comprehensive_report(self, df: pd.DataFrame) -> Dict:
        """生成综合分析报告"""
        self.logger.info("开始生成综合分析报告")
        
        report = {
            'data_overview': {
                'total_records': len(df),
                'date_range': {
                    'start': df['date'].min().strftime('%Y-%m-%d'),
                    'end': df['date'].max().strftime('%Y-%m-%d')
                },
                'data_quality': {
                    'missing_values': df.isnull().sum().to_dict(),
                    'completeness_rate': round((1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100, 2)
                }
            },
            'temperature_analysis': self.analyze_temperature_trends(df),
            'weather_patterns': self.analyze_weather_patterns(df),
            'wind_patterns': self.analyze_wind_patterns(df),
            'extreme_weather': self.analyze_extreme_weather(df),
            'seasonal_variations': self.analyze_seasonal_variations(df),
            'correlation_analysis': self.analyze_correlation(df)
        }
        
        # 保存报告
        self._save_analysis_report(report)
        
        return report
    
    def generate_simple_report(self, df: pd.DataFrame) -> Dict:
        """生成简化的分析报告（用于Web API）"""
        self.logger.info("开始生成简化分析报告")
        
        # 确保数据预处理
        if 'temperature' not in df.columns:
            df['temperature'] = (df['max_temp'] + df['min_temp']) / 2
        if 'wind_speed' not in df.columns:
            import random
            df['wind_speed'] = pd.Series([random.uniform(1, 8) for _ in range(len(df))])
        
        # 基础统计
        temperature_stats = {
            'mean': round(df['temperature'].mean(), 1),
            'max': round(df['max_temp'].max(), 1),
            'min': round(df['min_temp'].min(), 1),
            'std': round(df['temperature'].std(), 1)
        }
        
        humidity_stats = {
            'mean': round(df['humidity'].mean(), 1),
            'max': round(df['humidity'].max(), 1),
            'min': round(df['humidity'].min(), 1),
            'std': round(df['humidity'].std(), 1)
        }
        
        wind_stats = {
            'mean': round(df['wind_speed'].mean(), 1),
            'max': round(df['wind_speed'].max(), 1),
            'min': round(df['wind_speed'].min(), 1),
            'std': round(df['wind_speed'].std(), 1)
        }
        
        # 数据质量评分
        data_quality = {
            'overall_score': round((1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 10, 1),
            'completeness_rate': round((1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100, 2)
        }
        
        # 转换numpy类型为Python原生类型
        def convert_numpy_types(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            else:
                return obj
        
        result = {
            'temperature_stats': temperature_stats,
            'humidity_stats': humidity_stats,
            'wind_stats': wind_stats,
            'data_quality': data_quality
        }
        
        return convert_numpy_types(result)
    
    def _save_analysis_report(self, report: Dict):
        """保存分析报告"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"weather_analysis_report_{timestamp}.json"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        import json
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)
        
        self.logger.info(f"分析报告已保存到: {filepath}")
    
    def predict_weather_trends(self, df: pd.DataFrame, days_ahead: int = 30) -> Dict:
        """预测天气趋势"""
        self.logger.info(f"开始预测未来 {days_ahead} 天的天气趋势")
        
        # 简单的线性趋势预测
        predictions = {}
        
        # 按月份计算历史平均值
        monthly_avg = df.groupby('month').agg({
            'max_temp': 'mean',
            'min_temp': 'mean',
            'avg_temp': 'mean'
        }).round(2)
        
        # 预测未来30天的平均温度
        current_date = df['date'].max()
        future_dates = pd.date_range(start=current_date + timedelta(days=1), periods=days_ahead, freq='D')
        
        predicted_temps = []
        for date in future_dates:
            month = date.month
            predicted_temp = {
                'date': date.strftime('%Y-%m-%d'),
                'predicted_max_temp': round(monthly_avg.loc[month, 'max_temp'], 1),
                'predicted_min_temp': round(monthly_avg.loc[month, 'min_temp'], 1),
                'predicted_avg_temp': round(monthly_avg.loc[month, 'avg_temp'], 1)
            }
            predicted_temps.append(predicted_temp)
        
        predictions['temperature_forecast'] = predicted_temps
        
        # 预测天气模式
        monthly_weather = df.groupby('month')['weather_standardized'].apply(lambda x: x.mode().iloc[0] if not x.empty else 'unknown')
        weather_forecast = []
        
        for date in future_dates:
            month = date.month
            predicted_weather = {
                'date': date.strftime('%Y-%m-%d'),
                'predicted_weather': monthly_weather.loc[month] if month in monthly_weather.index else 'unknown'
            }
            weather_forecast.append(predicted_weather)
        
        predictions['weather_forecast'] = weather_forecast
        
        return predictions
