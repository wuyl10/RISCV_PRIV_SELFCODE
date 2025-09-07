"""
文件操作工具
"""

import os
import shutil
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
import tempfile
from datetime import datetime

def ensure_dir(path: Union[str, Path]) -> Path:
    """
    确保目录存在，如果不存在则创建
    
    Args:
        path: 目录路径
        
    Returns:
        Path对象
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path

def backup_file(file_path: Union[str, Path], backup_dir: Optional[Union[str, Path]] = None) -> Path:
    """
    备份文件
    
    Args:
        file_path: 源文件路径
        backup_dir: 备份目录，默认在源文件同目录下创建backup子目录
        
    Returns:
        备份文件路径
    """
    file_path = Path(file_path)
    
    if backup_dir is None:
        backup_dir = file_path.parent / "backup"
    else:
        backup_dir = Path(backup_dir)
    
    ensure_dir(backup_dir)
    
    # 生成备份文件名（添加时间戳）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
    backup_path = backup_dir / backup_name
    
    shutil.copy2(file_path, backup_path)
    return backup_path

def read_json_file(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    读取JSON文件
    
    Args:
        file_path: JSON文件路径
        
    Returns:
        解析后的字典
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_json_file(data: Dict[str, Any], file_path: Union[str, Path], indent: int = 2) -> None:
    """
    写入JSON文件
    
    Args:
        data: 要写入的数据
        file_path: 目标文件路径
        indent: 缩进空格数
    """
    file_path = Path(file_path)
    ensure_dir(file_path.parent)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)

def find_files(directory: Union[str, Path], 
               pattern: str = "*",
               recursive: bool = True,
               file_type: Optional[str] = None) -> List[Path]:
    """
    查找文件
    
    Args:
        directory: 搜索目录
        pattern: 文件名模式
        recursive: 是否递归搜索
        file_type: 文件类型过滤（如 '.py', '.c'）
        
    Returns:
        匹配的文件路径列表
    """
    directory = Path(directory)
    
    if recursive:
        files = list(directory.rglob(pattern))
    else:
        files = list(directory.glob(pattern))
    
    # 过滤文件类型
    if file_type:
        files = [f for f in files if f.suffix == file_type]
    
    # 只返回文件，不包括目录
    return [f for f in files if f.is_file()]

def get_file_size(file_path: Union[str, Path]) -> int:
    """
    获取文件大小（字节）
    
    Args:
        file_path: 文件路径
        
    Returns:
        文件大小
    """
    return Path(file_path).stat().st_size

def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小显示
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        格式化后的大小字符串
    """
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"

def clean_temp_files(temp_dir: Union[str, Path], max_age_hours: int = 24) -> int:
    """
    清理临时文件
    
    Args:
        temp_dir: 临时文件目录
        max_age_hours: 最大保留时间（小时）
        
    Returns:
        清理的文件数量
    """
    temp_dir = Path(temp_dir)
    if not temp_dir.exists():
        return 0
    
    current_time = datetime.now().timestamp()
    max_age_seconds = max_age_hours * 3600
    cleaned_count = 0
    
    for file_path in temp_dir.rglob("*"):
        if file_path.is_file():
            file_age = current_time - file_path.stat().st_mtime
            if file_age > max_age_seconds:
                try:
                    file_path.unlink()
                    cleaned_count += 1
                except OSError:
                    pass  # 忽略删除失败的文件
    
    return cleaned_count

def create_temp_directory(prefix: str = "priv_selfcode_") -> Path:
    """
    创建临时目录
    
    Args:
        prefix: 目录名前缀
        
    Returns:
        临时目录路径
    """
    temp_dir = Path(tempfile.mkdtemp(prefix=prefix))
    return temp_dir

def copy_directory_structure(src_dir: Union[str, Path], 
                           dst_dir: Union[str, Path],
                           include_files: bool = False) -> None:
    """
    复制目录结构
    
    Args:
        src_dir: 源目录
        dst_dir: 目标目录
        include_files: 是否包括文件（默认只复制目录结构）
    """
    src_dir = Path(src_dir)
    dst_dir = Path(dst_dir)
    
    for src_path in src_dir.rglob("*"):
        if src_path.is_dir():
            rel_path = src_path.relative_to(src_dir)
            dst_path = dst_dir / rel_path
            dst_path.mkdir(parents=True, exist_ok=True)
        elif include_files and src_path.is_file():
            rel_path = src_path.relative_to(src_dir)
            dst_path = dst_dir / rel_path
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_path, dst_path)

def get_directory_stats(directory: Union[str, Path]) -> Dict[str, Any]:
    """
    获取目录统计信息
    
    Args:
        directory: 目录路径
        
    Returns:
        统计信息字典
    """
    directory = Path(directory)
    if not directory.exists():
        return {}
    
    file_count = 0
    dir_count = 0
    total_size = 0
    file_types = {}
    
    for path in directory.rglob("*"):
        if path.is_file():
            file_count += 1
            size = path.stat().st_size
            total_size += size
            
            suffix = path.suffix.lower()
            if suffix in file_types:
                file_types[suffix] += 1
            else:
                file_types[suffix] = 1
        elif path.is_dir():
            dir_count += 1
    
    return {
        'total_files': file_count,
        'total_directories': dir_count,
        'total_size_bytes': total_size,
        'total_size_formatted': format_file_size(total_size),
        'file_types': file_types
    }
