# -*- coding: utf-8 -*-
"""
文件处理工具模块
负责文件的读写、格式转换等操作
"""

import os
import json
import pandas as pd
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import sys

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.config import OUTPUT_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR

class FileHandler:
    """文件处理工具类"""
    
    def __init__(self):
        """初始化文件处理器"""
        self.logger = self._setup_logger()
        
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
    
    def save_json(self, data: Any, filename: str, directory: str = OUTPUT_DIR) -> str:
        """保存数据为JSON格式"""
        filepath = os.path.join(directory, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            
            self.logger.info(f"JSON文件已保存到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存JSON文件失败: {e}")
            raise
    
    def load_json(self, filepath: str) -> Any:
        """加载JSON文件"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.logger.info(f"JSON文件已加载: {filepath}")
            return data
            
        except Exception as e:
            self.logger.error(f"加载JSON文件失败: {e}")
            raise
    
    def save_csv(self, df: pd.DataFrame, filename: str, directory: str = OUTPUT_DIR) -> str:
        """保存DataFrame为CSV格式"""
        filepath = os.path.join(directory, filename)
        
        try:
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            self.logger.info(f"CSV文件已保存到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存CSV文件失败: {e}")
            raise
    
    def load_csv(self, filepath: str) -> pd.DataFrame:
        """加载CSV文件"""
        try:
            df = pd.read_csv(filepath, encoding='utf-8-sig')
            self.logger.info(f"CSV文件已加载: {filepath}")
            return df
            
        except Exception as e:
            self.logger.error(f"加载CSV文件失败: {e}")
            raise
    
    def save_excel(self, df: pd.DataFrame, filename: str, directory: str = OUTPUT_DIR, 
                   sheet_name: str = 'Sheet1') -> str:
        """保存DataFrame为Excel格式"""
        filepath = os.path.join(directory, filename)
        
        try:
            df.to_excel(filepath, index=False, sheet_name=sheet_name)
            self.logger.info(f"Excel文件已保存到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"保存Excel文件失败: {e}")
            raise
    
    def load_excel(self, filepath: str, sheet_name: str = 0) -> pd.DataFrame:
        """加载Excel文件"""
        try:
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            self.logger.info(f"Excel文件已加载: {filepath}")
            return df
            
        except Exception as e:
            self.logger.error(f"加载Excel文件失败: {e}")
            raise
    
    def get_latest_file(self, directory: str, pattern: str = "*.json") -> Optional[str]:
        """获取目录中最新的文件"""
        try:
            import glob
            
            files = glob.glob(os.path.join(directory, pattern))
            if not files:
                return None
            
            # 按修改时间排序，返回最新的文件
            latest_file = max(files, key=os.path.getmtime)
            return latest_file
            
        except Exception as e:
            self.logger.error(f"获取最新文件失败: {e}")
            return None
    
    def list_files(self, directory: str, pattern: str = "*") -> List[str]:
        """列出目录中的文件"""
        try:
            import glob
            
            files = glob.glob(os.path.join(directory, pattern))
            return sorted(files)
            
        except Exception as e:
            self.logger.error(f"列出文件失败: {e}")
            return []
    
    def create_backup(self, filepath: str) -> str:
        """创建文件备份"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = f"{filepath}.backup_{timestamp}"
            
            import shutil
            shutil.copy2(filepath, backup_path)
            
            self.logger.info(f"文件备份已创建: {backup_path}")
            return backup_path
            
        except Exception as e:
            self.logger.error(f"创建备份失败: {e}")
            raise
    
    def cleanup_old_files(self, directory: str, days: int = 30, pattern: str = "*") -> int:
        """清理旧文件"""
        try:
            import glob
            import time
            
            files = glob.glob(os.path.join(directory, pattern))
            cutoff_time = time.time() - (days * 24 * 60 * 60)
            
            deleted_count = 0
            for file_path in files:
                if os.path.getmtime(file_path) < cutoff_time:
                    os.remove(file_path)
                    deleted_count += 1
                    self.logger.info(f"已删除旧文件: {file_path}")
            
            self.logger.info(f"清理完成，共删除 {deleted_count} 个文件")
            return deleted_count
            
        except Exception as e:
            self.logger.error(f"清理文件失败: {e}")
            return 0
    
    def export_summary_report(self, data: Dict, filename: str = None) -> str:
        """导出摘要报告"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"weather_summary_report_{timestamp}.txt"
        
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("上海市天气数据摘要报告\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # 写入数据概览
                if 'data_overview' in data:
                    overview = data['data_overview']
                    f.write("数据概览:\n")
                    f.write(f"  总记录数: {overview.get('total_records', 'N/A')}\n")
                    f.write(f"  时间范围: {overview.get('date_range', {}).get('start', 'N/A')} 至 {overview.get('date_range', {}).get('end', 'N/A')}\n")
                    f.write(f"  数据完整性: {overview.get('data_quality', {}).get('completeness_rate', 'N/A')}%\n\n")
                
                # 写入温度分析
                if 'temperature_analysis' in data:
                    temp_analysis = data['temperature_analysis']
                    f.write("温度分析:\n")
                    if 'temperature_trends' in temp_analysis:
                        trends = temp_analysis['temperature_trends']
                        f.write(f"  温度趋势: {trends.get('trend', 'N/A')}\n")
                        f.write(f"  趋势斜率: {trends.get('slope', 'N/A')}\n")
                        f.write(f"  相关性: {trends.get('r_squared', 'N/A')}\n\n")
                
                # 写入天气模式
                if 'weather_patterns' in data:
                    weather_patterns = data['weather_patterns']
                    f.write("天气模式:\n")
                    if 'overall_weather_percentage' in weather_patterns:
                        for weather, percentage in list(weather_patterns['overall_weather_percentage'].items())[:5]:
                            f.write(f"  {weather}: {percentage}%\n")
                    f.write("\n")
                
                # 写入数据质量
                if 'overall_quality_score' in data:
                    f.write("数据质量:\n")
                    f.write(f"  总体评分: {data['overall_quality_score']}%\n")
                    f.write(f"  质量等级: {data.get('overall_quality_rating', 'N/A')}\n")
            
            self.logger.info(f"摘要报告已保存到: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"导出摘要报告失败: {e}")
            raise
