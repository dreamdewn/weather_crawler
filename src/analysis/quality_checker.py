# -*- coding: utf-8 -*-
"""
数据质量检查模块
负责检查数据的时效性、完整性、结构化和可预测性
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
from config.config import QUALITY_CONFIG, OUTPUT_DIR

class DataQualityChecker:
    """数据质量检查器"""
    
    def __init__(self):
        """初始化质量检查器"""
        self.logger = self._setup_logger()
        self.quality_config = QUALITY_CONFIG
        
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
    
    def check_timeliness(self, df: pd.DataFrame) -> Dict:
        """检查数据时效性"""
        self.logger.info("开始检查数据时效性")
        
        # 检查数据的时间范围
        date_range = {
            'start_date': df['date'].min(),
            'end_date': df['date'].max(),
            'total_days': (df['date'].max() - df['date'].min()).days + 1,
            'actual_records': len(df)
        }
        
        # 检查数据连续性
        df_sorted = df.sort_values('date')
        date_diff = df_sorted['date'].diff().dt.days
        missing_days = date_diff[date_diff > 1].sum() - len(date_diff[date_diff > 1])
        
        # 计算时效性指标
        timeliness_score = {
            'data_coverage': round(len(df) / date_range['total_days'] * 100, 2),
            'missing_days': int(missing_days),
            'continuity_score': round((1 - missing_days / date_range['total_days']) * 100, 2),
            'latest_data_age': (datetime.now() - df['date'].max()).days,
            'timeliness_rating': self._rate_timeliness(date_range['total_days'], missing_days, date_range['latest_data_age'])
        }
        
        return {
            'date_range': date_range,
            'timeliness_metrics': timeliness_score
        }
    
    def _rate_timeliness(self, total_days: int, missing_days: int, latest_age: int) -> str:
        """评估时效性等级"""
        coverage_rate = (total_days - missing_days) / total_days
        
        if coverage_rate >= 0.95 and latest_age <= 1:
            return 'excellent'
        elif coverage_rate >= 0.9 and latest_age <= 3:
            return 'good'
        elif coverage_rate >= 0.8 and latest_age <= 7:
            return 'fair'
        else:
            return 'poor'
    
    def check_completeness(self, df: pd.DataFrame) -> Dict:
        """检查数据完整性"""
        self.logger.info("开始检查数据完整性")
        
        # 计算缺失值统计
        missing_stats = df.isnull().sum()
        missing_percentage = (missing_stats / len(df) * 100).round(2)
        
        # 检查关键字段的完整性
        key_fields = ['date', 'max_temp', 'min_temp', 'weather']
        key_field_completeness = {}
        
        for field in key_fields:
            if field in df.columns:
                missing_count = df[field].isnull().sum()
                completeness_rate = (1 - missing_count / len(df)) * 100
                key_field_completeness[field] = {
                    'missing_count': int(missing_count),
                    'completeness_rate': round(completeness_rate, 2),
                    'status': 'complete' if completeness_rate >= 95 else 'incomplete'
                }
        
        # 计算整体完整性评分
        overall_completeness = (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        
        # 检查数据一致性
        consistency_issues = self._check_data_consistency(df)
        
        return {
            'missing_value_stats': missing_stats.to_dict(),
            'missing_percentage': missing_percentage.to_dict(),
            'key_field_completeness': key_field_completeness,
            'overall_completeness_rate': round(overall_completeness, 2),
            'completeness_rating': self._rate_completeness(overall_completeness),
            'consistency_issues': consistency_issues
        }
    
    def _check_data_consistency(self, df: pd.DataFrame) -> Dict:
        """检查数据一致性"""
        issues = []
        
        # 检查温度逻辑一致性
        if 'max_temp' in df.columns and 'min_temp' in df.columns:
            invalid_temp = df[df['max_temp'] < df['min_temp']]
            if len(invalid_temp) > 0:
                issues.append({
                    'type': 'temperature_logic',
                    'description': '最高温度低于最低温度',
                    'count': len(invalid_temp),
                    'severity': 'high'
                })
        
        # 检查温度范围合理性
        if 'max_temp' in df.columns:
            extreme_high = df[df['max_temp'] > self.quality_config['temp_range']['max_temp']]
            if len(extreme_high) > 0:
                issues.append({
                    'type': 'extreme_high_temperature',
                    'description': f"最高温度超过合理范围({self.quality_config['temp_range']['max_temp']}°C)",
                    'count': len(extreme_high),
                    'severity': 'medium'
                })
        
        if 'min_temp' in df.columns:
            extreme_low = df[df['min_temp'] < self.quality_config['temp_range']['min_temp']]
            if len(extreme_low) > 0:
                issues.append({
                    'type': 'extreme_low_temperature',
                    'description': f"最低温度低于合理范围({self.quality_config['temp_range']['min_temp']}°C)",
                    'count': len(extreme_low),
                    'severity': 'medium'
                })
        
        return {
            'total_issues': len(issues),
            'issues': issues
        }
    
    def _rate_completeness(self, completeness_rate: float) -> str:
        """评估完整性等级"""
        if completeness_rate >= 95:
            return 'excellent'
        elif completeness_rate >= 90:
            return 'good'
        elif completeness_rate >= 80:
            return 'fair'
        else:
            return 'poor'
    
    def check_structuredness(self, df: pd.DataFrame) -> Dict:
        """检查数据结构化程度"""
        self.logger.info("开始检查数据结构化程度")
        
        # 检查数据类型一致性
        data_types = df.dtypes.to_dict()
        type_consistency = {}
        
        for column, dtype in data_types.items():
            if dtype == 'object':
                # 检查字符串格式一致性
                non_null_values = df[column].dropna()
                if len(non_null_values) > 0:
                    # 检查是否有异常格式
                    sample_values = non_null_values.head(10).tolist()
                    type_consistency[column] = {
                        'type': str(dtype),
                        'sample_values': sample_values,
                        'format_consistency': 'check_required'
                    }
            else:
                type_consistency[column] = {
                    'type': str(dtype),
                    'format_consistency': 'consistent'
                }
        
        # 检查字段标准化程度
        standardization_score = self._check_standardization(df)
        
        # 检查数据格式规范性
        format_compliance = self._check_format_compliance(df)
        
        return {
            'data_types': type_consistency,
            'standardization_score': standardization_score,
            'format_compliance': format_compliance,
            'structuredness_rating': self._rate_structuredness(standardization_score, format_compliance)
        }
    
    def _check_standardization(self, df: pd.DataFrame) -> Dict:
        """检查数据标准化程度"""
        score = 0
        total_checks = 0
        
        # 检查日期格式
        if 'date' in df.columns:
            total_checks += 1
            try:
                pd.to_datetime(df['date'])
                score += 1
            except:
                pass
        
        # 检查温度数据格式
        if 'max_temp' in df.columns:
            total_checks += 1
            if pd.api.types.is_numeric_dtype(df['max_temp']):
                score += 1
        
        if 'min_temp' in df.columns:
            total_checks += 1
            if pd.api.types.is_numeric_dtype(df['min_temp']):
                score += 1
        
        # 检查天气状况标准化
        if 'weather_standardized' in df.columns:
            total_checks += 1
            unique_weather = df['weather_standardized'].nunique()
            if unique_weather <= 20:  # 合理的天气类型数量
                score += 1
        
        return {
            'score': score,
            'total_checks': total_checks,
            'percentage': round(score / total_checks * 100, 2) if total_checks > 0 else 0
        }
    
    def _check_format_compliance(self, df: pd.DataFrame) -> Dict:
        """检查格式合规性"""
        compliance_issues = []
        
        # 检查日期格式
        if 'date' in df.columns:
            try:
                pd.to_datetime(df['date'])
            except Exception as e:
                compliance_issues.append({
                    'field': 'date',
                    'issue': 'invalid_date_format',
                    'description': str(e)
                })
        
        # 检查数值字段
        numeric_fields = ['max_temp', 'min_temp', 'avg_temp']
        for field in numeric_fields:
            if field in df.columns:
                non_numeric = df[field].apply(lambda x: not pd.isna(x) and not isinstance(x, (int, float)))
                if non_numeric.any():
                    compliance_issues.append({
                        'field': field,
                        'issue': 'non_numeric_values',
                        'count': non_numeric.sum()
                    })
        
        return {
            'total_issues': len(compliance_issues),
            'issues': compliance_issues
        }
    
    def _rate_structuredness(self, standardization_score: Dict, format_compliance: Dict) -> str:
        """评估结构化程度等级"""
        standardization_rate = standardization_score['percentage']
        compliance_issues = format_compliance['total_issues']
        
        if standardization_rate >= 90 and compliance_issues == 0:
            return 'excellent'
        elif standardization_rate >= 80 and compliance_issues <= 2:
            return 'good'
        elif standardization_rate >= 70 and compliance_issues <= 5:
            return 'fair'
        else:
            return 'poor'
    
    def check_predictability(self, df: pd.DataFrame) -> Dict:
        """检查数据可预测性"""
        self.logger.info("开始检查数据可预测性")
        
        # 计算时间序列的稳定性
        stability_metrics = self._calculate_stability_metrics(df)
        
        # 计算数据的周期性
        periodicity_metrics = self._calculate_periodicity_metrics(df)
        
        # 计算数据的趋势性
        trend_metrics = self._calculate_trend_metrics(df)
        
        # 计算数据的噪声水平
        noise_metrics = self._calculate_noise_metrics(df)
        
        # 综合可预测性评分
        predictability_score = self._calculate_predictability_score(
            stability_metrics, periodicity_metrics, trend_metrics, noise_metrics
        )
        
        return {
            'stability_metrics': stability_metrics,
            'periodicity_metrics': periodicity_metrics,
            'trend_metrics': trend_metrics,
            'noise_metrics': noise_metrics,
            'predictability_score': predictability_score,
            'predictability_rating': self._rate_predictability(predictability_score)
        }
    
    def _calculate_stability_metrics(self, df: pd.DataFrame) -> Dict:
        """计算稳定性指标"""
        if 'avg_temp' not in df.columns:
            return {'error': 'avg_temp column not found'}
        
        # 计算变异系数
        cv = df['avg_temp'].std() / df['avg_temp'].mean() if df['avg_temp'].mean() != 0 else 0
        
        # 计算自相关
        temp_series = df['avg_temp'].dropna()
        if len(temp_series) > 1:
            autocorr = temp_series.autocorr(lag=1)
        else:
            autocorr = 0
        
        return {
            'coefficient_of_variation': round(cv, 4),
            'autocorrelation_lag1': round(autocorr, 4),
            'stability_score': round((1 - cv) * 100, 2) if cv <= 1 else 0
        }
    
    def _calculate_periodicity_metrics(self, df: pd.DataFrame) -> Dict:
        """计算周期性指标"""
        if 'avg_temp' not in df.columns or 'month' not in df.columns:
            return {'error': 'required columns not found'}
        
        # 计算月度温度的标准差
        monthly_std = df.groupby('month')['avg_temp'].std()
        periodicity_strength = 1 - (monthly_std.mean() / df['avg_temp'].std())
        
        # 计算季节性指数
        monthly_avg = df.groupby('month')['avg_temp'].mean()
        overall_avg = df['avg_temp'].mean()
        seasonal_index = monthly_avg / overall_avg
        
        return {
            'periodicity_strength': round(periodicity_strength, 4),
            'seasonal_index': seasonal_index.round(4).to_dict(),
            'periodicity_score': round(max(0, periodicity_strength) * 100, 2)
        }
    
    def _calculate_trend_metrics(self, df: pd.DataFrame) -> Dict:
        """计算趋势指标"""
        if 'avg_temp' not in df.columns or 'date' not in df.columns:
            return {'error': 'required columns not found'}
        
        # 线性趋势分析
        df_sorted = df.sort_values('date')
        temp_series = df_sorted['avg_temp'].dropna()
        
        if len(temp_series) < 2:
            return {'error': 'insufficient data for trend analysis'}
        
        # 计算趋势斜率
        x = np.arange(len(temp_series))
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, temp_series)
        
        # 趋势强度
        trend_strength = abs(r_value)
        
        return {
            'trend_slope': round(slope, 4),
            'trend_correlation': round(r_value, 4),
            'trend_p_value': round(p_value, 4),
            'trend_strength': round(trend_strength, 4),
            'trend_score': round(trend_strength * 100, 2)
        }
    
    def _calculate_noise_metrics(self, df: pd.DataFrame) -> Dict:
        """计算噪声指标"""
        if 'avg_temp' not in df.columns:
            return {'error': 'avg_temp column not found'}
        
        temp_series = df['avg_temp'].dropna()
        
        if len(temp_series) < 3:
            return {'error': 'insufficient data for noise analysis'}
        
        # 计算一阶差分的标准差（噪声水平）
        diff_series = temp_series.diff().dropna()
        noise_level = diff_series.std()
        
        # 计算信噪比
        signal_level = temp_series.std()
        snr = signal_level / noise_level if noise_level > 0 else 0
        
        return {
            'noise_level': round(noise_level, 4),
            'signal_level': round(signal_level, 4),
            'signal_to_noise_ratio': round(snr, 4),
            'noise_score': round(min(100, snr * 10), 2)  # 转换为0-100分
        }
    
    def _calculate_predictability_score(self, stability: Dict, periodicity: Dict, 
                                      trend: Dict, noise: Dict) -> float:
        """计算综合可预测性评分"""
        scores = []
        
        if 'stability_score' in stability:
            scores.append(stability['stability_score'])
        
        if 'periodicity_score' in periodicity:
            scores.append(periodicity['periodicity_score'])
        
        if 'trend_score' in trend:
            scores.append(trend['trend_score'])
        
        if 'noise_score' in noise:
            scores.append(noise['noise_score'])
        
        return round(np.mean(scores), 2) if scores else 0
    
    def _rate_predictability(self, score: float) -> str:
        """评估可预测性等级"""
        if score >= 80:
            return 'excellent'
        elif score >= 60:
            return 'good'
        elif score >= 40:
            return 'fair'
        else:
            return 'poor'
    
    def generate_quality_report(self, df: pd.DataFrame) -> Dict:
        """生成数据质量报告"""
        self.logger.info("开始生成数据质量报告")
        
        quality_report = {
            'report_timestamp': datetime.now().isoformat(),
            'data_overview': {
                'total_records': len(df),
                'total_columns': len(df.columns),
                'date_range': {
                    'start': df['date'].min().strftime('%Y-%m-%d'),
                    'end': df['date'].max().strftime('%Y-%m-%d')
                }
            },
            'timeliness_analysis': self.check_timeliness(df),
            'completeness_analysis': self.check_completeness(df),
            'structuredness_analysis': self.check_structuredness(df),
            'predictability_analysis': self.check_predictability(df)
        }
        
        # 计算总体质量评分
        overall_score = self._calculate_overall_quality_score(quality_report)
        quality_report['overall_quality_score'] = overall_score
        quality_report['overall_quality_rating'] = self._rate_overall_quality(overall_score)
        
        # 保存质量报告
        self._save_quality_report(quality_report)
        
        return quality_report
    
    def _calculate_overall_quality_score(self, report: Dict) -> float:
        """计算总体质量评分"""
        scores = []
        
        # 时效性评分
        timeliness_score = report['timeliness_analysis']['timeliness_metrics']['data_coverage']
        scores.append(timeliness_score)
        
        # 完整性评分
        completeness_score = report['completeness_analysis']['overall_completeness_rate']
        scores.append(completeness_score)
        
        # 结构化评分
        structuredness_score = report['structuredness_analysis']['standardization_score']['percentage']
        scores.append(structuredness_score)
        
        # 可预测性评分
        predictability_score = report['predictability_analysis']['predictability_score']
        scores.append(predictability_score)
        
        return round(np.mean(scores), 2)
    
    def _rate_overall_quality(self, score: float) -> str:
        """评估总体质量等级"""
        if score >= 90:
            return 'excellent'
        elif score >= 80:
            return 'good'
        elif score >= 70:
            return 'fair'
        else:
            return 'poor'
    
    def _save_quality_report(self, report: Dict):
        """保存质量报告"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"data_quality_report_{timestamp}.json"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        import json
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)
        
        self.logger.info(f"数据质量报告已保存到: {filepath}")
