# -*- coding: utf-8 -*-
"""
数据清理工具
用于自动清理过期的数据文件
"""

import os
import glob
from datetime import datetime, timedelta
from typing import List, Optional
import logging

class DataCleaner:
    """数据清理器"""
    
    def __init__(self, retention_days: int = 30, max_files_per_type: int = 5):
        """
        初始化数据清理器
        
        Args:
            retention_days: 数据保留天数
            max_files_per_type: 每种类型文件的最大保留数量
        """
        self.retention_days = retention_days
        self.max_files_per_type = max_files_per_type
        self.logger = logging.getLogger(__name__)
    
    def clean_old_files(self, data_dir: str = 'data') -> dict:
        """
        清理旧的数据文件
        
        Args:
            data_dir: 数据目录路径
            
        Returns:
            清理结果统计
        """
        results = {
            'raw_files_removed': 0,
            'processed_files_removed': 0,
            'output_files_removed': 0,
            'total_size_freed': 0
        }
        
        try:
            # 清理raw目录
            raw_removed, raw_size = self._clean_directory(
                os.path.join(data_dir, 'raw'), 
                '*.json'
            )
            results['raw_files_removed'] = raw_removed
            results['total_size_freed'] += raw_size
            
            # 清理processed目录
            processed_removed, processed_size = self._clean_directory(
                os.path.join(data_dir, 'processed'), 
                '*.csv'
            )
            results['processed_files_removed'] = processed_removed
            results['total_size_freed'] += processed_size
            
            # 清理output目录
            output_removed, output_size = self._clean_directory(
                os.path.join(data_dir, 'output'), 
                '*.png'
            )
            results['output_files_removed'] = output_removed
            results['total_size_freed'] += output_size
            
            self.logger.info(f"数据清理完成: 删除了 {sum(results.values())} 个文件，释放了 {results['total_size_freed']} 字节")
            
        except Exception as e:
            self.logger.error(f"数据清理失败: {e}")
            
        return results
    
    def _clean_directory(self, directory: str, pattern: str) -> tuple:
        """
        清理指定目录中的文件
        
        Args:
            directory: 目录路径
            pattern: 文件模式
            
        Returns:
            (删除文件数量, 释放空间大小)
        """
        if not os.path.exists(directory):
            return 0, 0
            
        files = glob.glob(os.path.join(directory, pattern))
        if not files:
            return 0, 0
        
        # 按修改时间排序
        files_with_time = []
        for file_path in files:
            try:
                mtime = os.path.getmtime(file_path)
                files_with_time.append((file_path, mtime))
            except OSError:
                continue
        
        files_with_time.sort(key=lambda x: x[1], reverse=True)
        
        # 计算删除阈值
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        cutoff_timestamp = cutoff_date.timestamp()
        
        removed_count = 0
        freed_size = 0
        
        # 删除过期文件
        for file_path, mtime in files_with_time:
            if mtime < cutoff_timestamp:
                try:
                    file_size = os.path.getsize(file_path)
                    os.remove(file_path)
                    removed_count += 1
                    freed_size += file_size
                    self.logger.debug(f"删除过期文件: {file_path}")
                except OSError as e:
                    self.logger.warning(f"无法删除文件 {file_path}: {e}")
        
        # 如果文件数量仍然超过限制，删除最旧的文件
        remaining_files = [f for f, _ in files_with_time if f not in [f for f, _ in files_with_time if os.path.getmtime(f) < cutoff_timestamp]]
        
        if len(remaining_files) > self.max_files_per_type:
            files_to_remove = remaining_files[self.max_files_per_type:]
            for file_path in files_to_remove:
                try:
                    file_size = os.path.getsize(file_path)
                    os.remove(file_path)
                    removed_count += 1
                    freed_size += file_size
                    self.logger.debug(f"删除超量文件: {file_path}")
                except OSError as e:
                    self.logger.warning(f"无法删除文件 {file_path}: {e}")
        
        return removed_count, freed_size
    
    def get_storage_info(self, data_dir: str = 'data') -> dict:
        """
        获取存储信息
        
        Args:
            data_dir: 数据目录路径
            
        Returns:
            存储信息统计
        """
        info = {
            'raw_files': 0,
            'processed_files': 0,
            'output_files': 0,
            'total_size': 0,
            'raw_size': 0,
            'processed_size': 0,
            'output_size': 0
        }
        
        try:
            # 统计raw目录
            raw_files = glob.glob(os.path.join(data_dir, 'raw', '*.json'))
            info['raw_files'] = len(raw_files)
            for file_path in raw_files:
                try:
                    info['raw_size'] += os.path.getsize(file_path)
                except OSError:
                    pass
            
            # 统计processed目录
            processed_files = glob.glob(os.path.join(data_dir, 'processed', '*.csv'))
            info['processed_files'] = len(processed_files)
            for file_path in processed_files:
                try:
                    info['processed_size'] += os.path.getsize(file_path)
                except OSError:
                    pass
            
            # 统计output目录
            output_files = glob.glob(os.path.join(data_dir, 'output', '*.png'))
            info['output_files'] = len(output_files)
            for file_path in output_files:
                try:
                    info['output_size'] += os.path.getsize(file_path)
                except OSError:
                    pass
            
            info['total_size'] = info['raw_size'] + info['processed_size'] + info['output_size']
            
        except Exception as e:
            self.logger.error(f"获取存储信息失败: {e}")
            
        return info

def format_size(size_bytes: int) -> str:
    """格式化文件大小"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"
