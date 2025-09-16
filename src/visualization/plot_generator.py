# -*- coding: utf-8 -*-
"""
数据可视化模块
负责生成各种天气数据的图表和可视化
"""

# 设置matplotlib使用非交互式后端，避免Tkinter错误
import matplotlib
matplotlib.use('Agg')  # 使用Agg后端，不依赖GUI
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
import os
import sys
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.config import VISUALIZATION_CONFIG, OUTPUT_DIR

class WeatherPlotGenerator:
    """天气数据可视化生成器"""
    
    def __init__(self):
        """初始化可视化生成器"""
        self.logger = self._setup_logger()
        self._setup_matplotlib()
        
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
    
    def _setup_matplotlib(self):
        """设置matplotlib配置"""
        plt.rcParams['font.sans-serif'] = VISUALIZATION_CONFIG['font_family']
        plt.rcParams['axes.unicode_minus'] = False
        plt.rcParams['figure.dpi'] = VISUALIZATION_CONFIG['dpi']
        plt.style.use(VISUALIZATION_CONFIG['style'])
        
        # 确保中文字体正确显示
        import matplotlib.font_manager as fm
        available_fonts = [f.name for f in fm.fontManager.ttflist]
        chinese_fonts = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans', 'Arial Unicode MS']
        
        for font in chinese_fonts:
            if font in available_fonts:
                plt.rcParams['font.sans-serif'] = [font] + plt.rcParams['font.sans-serif']
                break
        
    def plot_temperature_trends(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """绘制温度趋势图"""
        self.logger.info("开始绘制温度趋势图")
        
        fig, axes = plt.subplots(2, 2, figsize=VISUALIZATION_CONFIG['figure_size'])
        fig.suptitle('上海市温度趋势分析', fontsize=16, fontweight='bold')
        
        # 1. 时间序列温度图
        ax1 = axes[0, 0]
        ax1.plot(df['date'], df['max_temp'], label='最高温度', color=VISUALIZATION_CONFIG['colors']['warning'], linewidth=1.5)
        ax1.plot(df['date'], df['min_temp'], label='最低温度', color=VISUALIZATION_CONFIG['colors']['info'], linewidth=1.5)
        ax1.plot(df['date'], df['avg_temp'], label='平均温度', color=VISUALIZATION_CONFIG['colors']['primary'], linewidth=2)
        ax1.set_title('温度时间序列')
        ax1.set_xlabel('日期')
        ax1.set_ylabel('温度 (°C)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. 月度平均温度
        ax2 = axes[0, 1]
        monthly_avg = df.groupby('month')['avg_temp'].mean()
        months = ['1月', '2月', '3月', '4月', '5月', '6月', 
                 '7月', '8月', '9月', '10月', '11月', '12月']
        ax2.bar(monthly_avg.index, monthly_avg.values, color=VISUALIZATION_CONFIG['colors']['secondary'])
        ax2.set_title('月度平均温度')
        ax2.set_xlabel('月份')
        ax2.set_ylabel('平均温度 (°C)')
        ax2.set_xticks(range(1, 13))
        ax2.set_xticklabels(months, rotation=45)
        ax2.grid(True, alpha=0.3)
        
        # 3. 季节性温度分布
        ax3 = axes[1, 0]
        seasonal_data = []
        seasons = []
        for season, months in [('春季', [3,4,5]), ('夏季', [6,7,8]), ('秋季', [9,10,11]), ('冬季', [12,1,2])]:
            season_data = df[df['month'].isin(months)]['avg_temp'].dropna()
            seasonal_data.append(season_data)
            seasons.append(season)
        
        ax3.boxplot(seasonal_data, labels=seasons)
        ax3.set_title('季节性温度分布')
        ax3.set_ylabel('温度 (°C)')
        ax3.grid(True, alpha=0.3)
        
        # 4. 温度范围分析
        ax4 = axes[1, 1]
        ax4.scatter(df['avg_temp'], df['temp_range'], alpha=0.6, color=VISUALIZATION_CONFIG['colors']['success'])
        ax4.set_title('平均温度与温差关系')
        ax4.set_xlabel('平均温度 (°C)')
        ax4.set_ylabel('温差 (°C)')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(OUTPUT_DIR, f"temperature_trends_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        plt.savefig(save_path, dpi=VISUALIZATION_CONFIG['dpi'], bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"温度趋势图已保存到: {save_path}")
        return save_path
    
    def plot_weather_patterns(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """绘制天气模式图"""
        self.logger.info("开始绘制天气模式图")
        
        fig, axes = plt.subplots(2, 2, figsize=VISUALIZATION_CONFIG['figure_size'])
        fig.suptitle('上海市天气模式分析', fontsize=16, fontweight='bold')
        
        # 1. 天气状况分布饼图
        ax1 = axes[0, 0]
        weather_counts = df['weather_standardized'].value_counts()
        colors = plt.cm.Set3(np.linspace(0, 1, len(weather_counts)))
        wedges, texts, autotexts = ax1.pie(weather_counts.values, labels=weather_counts.index, 
                                          autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('天气状况分布')
        
        # 2. 月度天气模式热力图
        ax2 = axes[0, 1]
        monthly_weather = df.groupby(['month', 'weather_standardized']).size().unstack(fill_value=0)
        monthly_weather_pct = monthly_weather.div(monthly_weather.sum(axis=1), axis=0) * 100
        
        sns.heatmap(monthly_weather_pct.T, annot=True, fmt='.1f', cmap='YlOrRd', ax=ax2)
        ax2.set_title('月度天气模式热力图')
        ax2.set_xlabel('月份')
        ax2.set_ylabel('天气状况')
        
        # 3. 季节性天气分布
        ax3 = axes[1, 0]
        seasonal_weather = df.groupby(['season', 'weather_standardized']).size().unstack(fill_value=0)
        seasonal_weather_pct = seasonal_weather.div(seasonal_weather.sum(axis=1), axis=0) * 100
        
        seasonal_weather_pct.plot(kind='bar', stacked=True, ax=ax3, colormap='tab10')
        ax3.set_title('季节性天气分布')
        ax3.set_xlabel('季节')
        ax3.set_ylabel('百分比 (%)')
        ax3.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax3.tick_params(axis='x', rotation=45)
        
        # 4. 天气类型与温度关系
        ax4 = axes[1, 1]
        weather_temp = df.groupby('weather_type')['avg_temp'].agg(['mean', 'std']).reset_index()
        ax4.bar(weather_temp['weather_type'], weather_temp['mean'], 
                yerr=weather_temp['std'], capsize=5, color=VISUALIZATION_CONFIG['colors']['primary'])
        ax4.set_title('不同天气类型的平均温度')
        ax4.set_xlabel('天气类型')
        ax4.set_ylabel('平均温度 (°C)')
        ax4.tick_params(axis='x', rotation=45)
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(OUTPUT_DIR, f"weather_patterns_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        plt.savefig(save_path, dpi=VISUALIZATION_CONFIG['dpi'], bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"天气模式图已保存到: {save_path}")
        return save_path
    
    def plot_wind_patterns(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """绘制风向模式图"""
        self.logger.info("开始绘制风向模式图")
        
        fig, axes = plt.subplots(2, 2, figsize=VISUALIZATION_CONFIG['figure_size'])
        fig.suptitle('上海市风向模式分析', fontsize=16, fontweight='bold')
        
        # 1. 风向分布饼图
        ax1 = axes[0, 0]
        wind_counts = df['wind_direction_standardized'].value_counts()
        colors = plt.cm.Pastel1(np.linspace(0, 1, len(wind_counts)))
        wedges, texts, autotexts = ax1.pie(wind_counts.values, labels=wind_counts.index, 
                                          autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('风向分布')
        
        # 2. 风向玫瑰图
        ax2 = axes[0, 1]
        self._plot_wind_rose(df, ax2)
        ax2.set_title('风向玫瑰图')
        
        # 3. 月度风向模式
        ax3 = axes[1, 0]
        monthly_wind = df.groupby(['month', 'wind_direction_standardized']).size().unstack(fill_value=0)
        monthly_wind_pct = monthly_wind.div(monthly_wind.sum(axis=1), axis=0) * 100
        
        sns.heatmap(monthly_wind_pct.T, annot=True, fmt='.1f', cmap='Blues', ax=ax3)
        ax3.set_title('月度风向模式热力图')
        ax3.set_xlabel('月份')
        ax3.set_ylabel('风向')
        
        # 4. 风向与温度关系
        ax4 = axes[1, 1]
        wind_temp = df.groupby('wind_direction_standardized')['avg_temp'].agg(['mean', 'std']).reset_index()
        ax4.bar(wind_temp['wind_direction_standardized'], wind_temp['mean'], 
                yerr=wind_temp['std'], capsize=5, color=VISUALIZATION_CONFIG['colors']['secondary'])
        ax4.set_title('不同风向的平均温度')
        ax4.set_xlabel('风向')
        ax4.set_ylabel('平均温度 (°C)')
        ax4.tick_params(axis='x', rotation=45)
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(OUTPUT_DIR, f"wind_patterns_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        plt.savefig(save_path, dpi=VISUALIZATION_CONFIG['dpi'], bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"风向模式图已保存到: {save_path}")
        return save_path
    
    def _plot_wind_rose(self, df: pd.DataFrame, ax):
        """绘制风向玫瑰图"""
        # 风向映射到角度
        wind_angles = {
            'north': 0, 'northeast': 45, 'east': 90, 'southeast': 135,
            'south': 180, 'southwest': 225, 'west': 270, 'northwest': 315,
            'calm': 0, 'light': 0
        }
        
        wind_counts = df['wind_direction_standardized'].value_counts()
        
        angles = []
        radii = []
        labels = []
        
        for wind, count in wind_counts.items():
            if wind in wind_angles:
                angles.append(np.radians(wind_angles[wind]))
                radii.append(count)
                labels.append(wind)
        
        # 绘制极坐标图
        ax = plt.subplot(2, 2, 2, projection='polar')
        bars = ax.bar(angles, radii, width=0.5, alpha=0.7, color=VISUALIZATION_CONFIG['colors']['primary'])
        ax.set_theta_zero_location('N')
        ax.set_theta_direction(-1)
        ax.set_title('风向玫瑰图')
        
        return ax
    
    def plot_extreme_weather(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """绘制极端天气分析图"""
        self.logger.info("开始绘制极端天气分析图")
        
        fig, axes = plt.subplots(2, 2, figsize=VISUALIZATION_CONFIG['figure_size'])
        fig.suptitle('上海市极端天气分析', fontsize=16, fontweight='bold')
        
        # 1. 极端高温分布
        ax1 = axes[0, 0]
        extreme_high = df[df['max_temp'] >= df['max_temp'].quantile(0.95)]
        ax1.hist(extreme_high['max_temp'], bins=20, alpha=0.7, color=VISUALIZATION_CONFIG['colors']['warning'])
        ax1.set_title('极端高温分布')
        ax1.set_xlabel('最高温度 (°C)')
        ax1.set_ylabel('频次')
        ax1.grid(True, alpha=0.3)
        
        # 2. 极端低温分布
        ax2 = axes[0, 1]
        extreme_low = df[df['min_temp'] <= df['min_temp'].quantile(0.05)]
        ax2.hist(extreme_low['min_temp'], bins=20, alpha=0.7, color=VISUALIZATION_CONFIG['colors']['info'])
        ax2.set_title('极端低温分布')
        ax2.set_xlabel('最低温度 (°C)')
        ax2.set_ylabel('频次')
        ax2.grid(True, alpha=0.3)
        
        # 3. 大温差分布
        ax3 = axes[1, 0]
        extreme_range = df[df['temp_range'] >= df['temp_range'].quantile(0.95)]
        ax3.hist(extreme_range['temp_range'], bins=20, alpha=0.7, color=VISUALIZATION_CONFIG['colors']['success'])
        ax3.set_title('大温差分布')
        ax3.set_xlabel('温差 (°C)')
        ax3.set_ylabel('频次')
        ax3.grid(True, alpha=0.3)
        
        # 4. 极端天气时间分布
        ax4 = axes[1, 1]
        extreme_days = pd.concat([
            extreme_high.assign(type='极端高温'),
            extreme_low.assign(type='极端低温'),
            extreme_range.assign(type='大温差')
        ])
        
        monthly_extreme = extreme_days.groupby(['month', 'type']).size().unstack(fill_value=0)
        monthly_extreme.plot(kind='bar', ax=ax4, colormap='viridis')
        ax4.set_title('极端天气月度分布')
        ax4.set_xlabel('月份')
        ax4.set_ylabel('天数')
        ax4.legend()
        ax4.tick_params(axis='x', rotation=45)
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(OUTPUT_DIR, f"extreme_weather_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        plt.savefig(save_path, dpi=VISUALIZATION_CONFIG['dpi'], bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"极端天气分析图已保存到: {save_path}")
        return save_path
    
    def plot_data_quality(self, quality_report: Dict, save_path: Optional[str] = None) -> str:
        """绘制数据质量分析图"""
        self.logger.info("开始绘制数据质量分析图")
        
        fig, axes = plt.subplots(2, 2, figsize=VISUALIZATION_CONFIG['figure_size'])
        fig.suptitle('数据质量分析报告', fontsize=16, fontweight='bold')
        
        # 1. 数据质量维度评分
        ax1 = axes[0, 0]
        quality_dimensions = ['时效性', '完整性', '结构化', '可预测性']
        quality_scores = [
            quality_report['timeliness_analysis']['timeliness_metrics']['data_coverage'],
            quality_report['completeness_analysis']['overall_completeness_rate'],
            quality_report['structuredness_analysis']['standardization_score']['percentage'],
            quality_report['predictability_analysis']['predictability_score']
        ]
        
        colors = [VISUALIZATION_CONFIG['colors']['primary'], 
                 VISUALIZATION_CONFIG['colors']['secondary'],
                 VISUALIZATION_CONFIG['colors']['success'],
                 VISUALIZATION_CONFIG['colors']['warning']]
        
        bars = ax1.bar(quality_dimensions, quality_scores, color=colors)
        ax1.set_title('数据质量维度评分')
        ax1.set_ylabel('评分 (%)')
        ax1.set_ylim(0, 100)
        
        # 添加数值标签
        for bar, score in zip(bars, quality_scores):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                    f'{score:.1f}%', ha='center', va='bottom')
        
        ax1.grid(True, alpha=0.3)
        
        # 2. 缺失值分析
        ax2 = axes[0, 1]
        missing_data = quality_report['completeness_analysis']['missing_percentage']
        fields = list(missing_data.keys())
        missing_rates = list(missing_data.values())
        
        ax2.barh(fields, missing_rates, color=VISUALIZATION_CONFIG['colors']['warning'])
        ax2.set_title('字段缺失率')
        ax2.set_xlabel('缺失率 (%)')
        ax2.grid(True, alpha=0.3)
        
        # 3. 数据完整性时间趋势
        ax3 = axes[1, 0]
        # 这里可以添加时间序列的完整性分析
        ax3.text(0.5, 0.5, '数据完整性时间趋势\n(需要更多历史数据)', 
                ha='center', va='center', transform=ax3.transAxes, fontsize=12)
        ax3.set_title('数据完整性时间趋势')
        
        # 4. 总体质量评分
        ax4 = axes[1, 1]
        overall_score = quality_report['overall_quality_score']
        overall_rating = quality_report['overall_quality_rating']
        
        # 创建仪表盘样式的图
        theta = np.linspace(0, np.pi, 100)
        r = np.ones_like(theta)
        
        ax4 = plt.subplot(2, 2, 4, projection='polar')
        ax4.plot(theta, r, 'k-', linewidth=2)
        ax4.fill_between(theta, 0, r, alpha=0.3, color=VISUALIZATION_CONFIG['colors']['primary'])
        
        # 添加评分指针
        score_angle = np.pi * (1 - overall_score / 100)
        ax4.plot([score_angle, score_angle], [0, 1], 'r-', linewidth=3)
        
        ax4.set_ylim(0, 1)
        ax4.set_title(f'总体质量评分\n{overall_score:.1f}% ({overall_rating})')
        ax4.set_xticks([])
        ax4.set_yticks([])
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(OUTPUT_DIR, f"data_quality_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        plt.savefig(save_path, dpi=VISUALIZATION_CONFIG['dpi'], bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"数据质量分析图已保存到: {save_path}")
        return save_path
    
    def plot_correlation_heatmap(self, df: pd.DataFrame, save_path: Optional[str] = None) -> str:
        """绘制相关性热力图"""
        self.logger.info("开始绘制相关性热力图")
        
        # 选择数值型列
        numeric_columns = ['max_temp', 'min_temp', 'avg_temp', 'temp_range', 'month', 'day', 'weekday']
        correlation_df = df[numeric_columns].corr()
        
        plt.figure(figsize=(10, 8))
        
        # 创建热力图
        mask = np.triu(np.ones_like(correlation_df, dtype=bool))
        sns.heatmap(correlation_df, mask=mask, annot=True, cmap='coolwarm', center=0,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8})
        
        plt.title('天气数据相关性热力图', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(OUTPUT_DIR, f"correlation_heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        plt.savefig(save_path, dpi=VISUALIZATION_CONFIG['dpi'], bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"相关性热力图已保存到: {save_path}")
        return save_path
    
    def generate_comprehensive_dashboard(self, df: pd.DataFrame, quality_report: Dict) -> str:
        """生成综合仪表盘"""
        self.logger.info("开始生成综合仪表盘")
        
        # 创建大图
        fig = plt.figure(figsize=(20, 16))
        fig.suptitle('上海市天气数据综合分析仪表盘', fontsize=20, fontweight='bold')
        
        # 1. 温度趋势 (左上)
        ax1 = plt.subplot(3, 3, 1)
        ax1.plot(df['date'], df['avg_temp'], color=VISUALIZATION_CONFIG['colors']['primary'], linewidth=2)
        ax1.set_title('平均温度趋势', fontsize=14)
        ax1.set_ylabel('温度 (°C)')
        ax1.grid(True, alpha=0.3)
        
        # 2. 月度温度分布 (中上)
        ax2 = plt.subplot(3, 3, 2)
        monthly_avg = df.groupby('month')['avg_temp'].mean()
        ax2.bar(monthly_avg.index, monthly_avg.values, color=VISUALIZATION_CONFIG['colors']['secondary'])
        ax2.set_title('月度平均温度', fontsize=14)
        ax2.set_xlabel('月份')
        ax2.set_ylabel('平均温度 (°C)')
        ax2.grid(True, alpha=0.3)
        
        # 3. 天气分布 (右上)
        ax3 = plt.subplot(3, 3, 3)
        weather_counts = df['weather_standardized'].value_counts().head(5)
        ax3.pie(weather_counts.values, labels=weather_counts.index, autopct='%1.1f%%')
        ax3.set_title('主要天气类型分布', fontsize=14)
        
        # 4. 风向分布 (左中)
        ax4 = plt.subplot(3, 3, 4)
        wind_counts = df['wind_direction_standardized'].value_counts().head(5)
        ax4.bar(wind_counts.index, wind_counts.values, color=VISUALIZATION_CONFIG['colors']['success'])
        ax4.set_title('主要风向分布', fontsize=14)
        ax4.set_xlabel('风向')
        ax4.set_ylabel('频次')
        ax4.tick_params(axis='x', rotation=45)
        
        # 5. 温度范围分布 (中中)
        ax5 = plt.subplot(3, 3, 5)
        ax5.hist(df['temp_range'], bins=30, alpha=0.7, color=VISUALIZATION_CONFIG['colors']['info'])
        ax5.set_title('温差分布', fontsize=14)
        ax5.set_xlabel('温差 (°C)')
        ax5.set_ylabel('频次')
        ax5.grid(True, alpha=0.3)
        
        # 6. 季节性分析 (右中)
        ax6 = plt.subplot(3, 3, 6)
        seasonal_avg = df.groupby('season')['avg_temp'].mean()
        seasons = ['春季', '夏季', '秋季', '冬季']
        season_values = [seasonal_avg.get('spring', 0), seasonal_avg.get('summer', 0), 
                        seasonal_avg.get('autumn', 0), seasonal_avg.get('winter', 0)]
        ax6.bar(seasons, season_values, color=VISUALIZATION_CONFIG['colors']['warning'])
        ax6.set_title('季节性平均温度', fontsize=14)
        ax6.set_ylabel('平均温度 (°C)')
        ax6.grid(True, alpha=0.3)
        
        # 7. 数据质量评分 (左下)
        ax7 = plt.subplot(3, 3, 7)
        quality_dimensions = ['时效性', '完整性', '结构化', '可预测性']
        quality_scores = [
            quality_report['timeliness_analysis']['timeliness_metrics']['data_coverage'],
            quality_report['completeness_analysis']['overall_completeness_rate'],
            quality_report['structuredness_analysis']['standardization_score']['percentage'],
            quality_report['predictability_analysis']['predictability_score']
        ]
        ax7.bar(quality_dimensions, quality_scores, color=VISUALIZATION_CONFIG['colors']['primary'])
        ax7.set_title('数据质量评分', fontsize=14)
        ax7.set_ylabel('评分 (%)')
        ax7.set_ylim(0, 100)
        ax7.tick_params(axis='x', rotation=45)
        
        # 8. 极端天气统计 (中下)
        ax8 = plt.subplot(3, 3, 8)
        extreme_stats = quality_report.get('extreme_weather', {}).get('extreme_statistics', {})
        extreme_types = ['极端高温', '极端低温', '大温差', '雨天']
        extreme_counts = [
            extreme_stats.get('extreme_high_temp_days', 0),
            extreme_stats.get('extreme_low_temp_days', 0),
            extreme_stats.get('extreme_temp_range_days', 0),
            extreme_stats.get('rainy_days', 0)
        ]
        ax8.bar(extreme_types, extreme_counts, color=VISUALIZATION_CONFIG['colors']['warning'])
        ax8.set_title('极端天气统计', fontsize=14)
        ax8.set_ylabel('天数')
        ax8.tick_params(axis='x', rotation=45)
        
        # 9. 数据概览 (右下)
        ax9 = plt.subplot(3, 3, 9)
        ax9.axis('off')
        overview_text = f"""
数据概览:
• 总记录数: {len(df):,}
• 时间范围: {df['date'].min().strftime('%Y-%m-%d')} 至 {df['date'].max().strftime('%Y-%m-%d')}
• 平均温度: {df['avg_temp'].mean():.1f}°C
• 最高温度: {df['max_temp'].max():.1f}°C
• 最低温度: {df['min_temp'].min():.1f}°C
• 总体质量评分: {quality_report['overall_quality_score']:.1f}%
        """
        ax9.text(0.1, 0.5, overview_text, transform=ax9.transAxes, fontsize=12, 
                verticalalignment='center', bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue"))
        
        plt.tight_layout()
        
        save_path = os.path.join(OUTPUT_DIR, f"comprehensive_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        plt.savefig(save_path, dpi=VISUALIZATION_CONFIG['dpi'], bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"综合仪表盘已保存到: {save_path}")
        return save_path
    
    
    def generate_all_plots(self, df: pd.DataFrame, quality_report: Dict) -> Dict[str, str]:
        """生成所有图表"""
        self.logger.info("开始生成所有图表")
        
        plots = {}
        
        try:
            plots['temperature_trends'] = self.plot_temperature_trends(df)
        except Exception as e:
            self.logger.error(f"生成温度趋势图失败: {e}")
        
        try:
            plots['weather_patterns'] = self.plot_weather_patterns(df)
        except Exception as e:
            self.logger.error(f"生成天气模式图失败: {e}")
        
        try:
            plots['wind_patterns'] = self.plot_wind_patterns(df)
        except Exception as e:
            self.logger.error(f"生成风向模式图失败: {e}")
        
        try:
            plots['extreme_weather'] = self.plot_extreme_weather(df)
        except Exception as e:
            self.logger.error(f"生成极端天气图失败: {e}")
        
        try:
            plots['data_quality'] = self.plot_data_quality(quality_report)
        except Exception as e:
            self.logger.error(f"生成数据质量图失败: {e}")
        
        try:
            plots['correlation_heatmap'] = self.plot_correlation_heatmap(df)
        except Exception as e:
            self.logger.error(f"生成相关性热力图失败: {e}")
        
        try:
            plots['comprehensive_dashboard'] = self.generate_comprehensive_dashboard(df, quality_report)
        except Exception as e:
            self.logger.error(f"生成综合仪表盘失败: {e}")
        
        self.logger.info(f"图表生成完成，共生成 {len(plots)} 个图表")
        return plots

    def plot_weather_analysis(self, df: pd.DataFrame, region: str = '徐家汇', save_path: Optional[str] = None) -> str:
        """绘制综合天气分析图表（4个子图）"""
        try:
            # 确保数据列存在且为数值型
            if 'date' in df.columns:
                df['日期'] = pd.to_datetime(df['date'])
            elif '日期' in df.columns:
                df['日期'] = pd.to_datetime(df['日期'])
            else:
                df['日期'] = pd.to_datetime(df.index)
            
            # 转换温度列为数值型
            temp_cols = ['max_temp', 'min_temp', 'humidity', 'pressure']
            for col in temp_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 创建4个子图
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle(f'{region}天气数据分析', fontsize=16, fontweight='bold')
            
            # 1. 温度趋势图
            ax1 = axes[0, 0]
            if 'max_temp' in df.columns and 'min_temp' in df.columns:
                ax1.plot(df['日期'], df['max_temp'], 'r-', label='最高温度', marker='o', linewidth=2)
                ax1.plot(df['日期'], df['min_temp'], 'b-', label='最低温度', marker='o', linewidth=2)
                ax1.fill_between(df['日期'], df['min_temp'], df['max_temp'], color='gray', alpha=0.1)
            ax1.set_title('温度趋势图', fontsize=14)
            ax1.set_xlabel('日期')
            ax1.set_ylabel('温度 (°C)')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            
            # 2. 天气类型分布
            ax2 = axes[0, 1]
            if 'weather' in df.columns:
                weather_counts = df['weather'].value_counts()
                colors = plt.cm.Set3(np.linspace(0, 1, len(weather_counts)))
                ax2.pie(weather_counts.values, labels=weather_counts.index, autopct='%1.1f%%',
                        colors=colors, startangle=90)
            ax2.set_title('天气类型分布', fontsize=14)
            
            # 3. 风向分布
            ax3 = axes[1, 0]
            if 'wind_direction' in df.columns:
                wind_counts = df['wind_direction'].value_counts()
                ax3.bar(range(len(wind_counts)), wind_counts.values, color='skyblue', edgecolor='black')
                ax3.set_xticks(range(len(wind_counts)))
                ax3.set_xticklabels(wind_counts.index, rotation=45, ha='right')
            ax3.set_title('风向分布', fontsize=14)
            ax3.set_xlabel('风向')
            ax3.set_ylabel('出现次数')
            
            # 4. 温湿度关系
            ax4 = axes[1, 1]
            if 'max_temp' in df.columns and 'humidity' in df.columns:
                scatter = ax4.scatter(df['max_temp'], df['humidity'], c=df.get('pressure', 0),
                                      cmap='viridis', alpha=0.7, s=50)
                plt.colorbar(scatter, ax=ax4, label='气压 (hPa)')
            ax4.set_title('温度-湿度关系', fontsize=14)
            ax4.set_xlabel('最高温度 (°C)')
            ax4.set_ylabel('相对湿度 (%)')
            
            plt.tight_layout()
            
            # 保存图表
            if save_path is None:
                os.makedirs('data/output', exist_ok=True)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                save_path = f'data/output/{region}_weather_analysis_{timestamp}.png'
            
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return save_path
            
        except Exception as e:
            print(f"绘制天气分析图表时出错: {e}")
            return ""

