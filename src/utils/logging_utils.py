"""
日志管理工具
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

def setup_logger(name: str, 
                log_file: Optional[str] = None, 
                level: str = 'INFO',
                console: bool = True,
                verbose: bool = False) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        log_file: 日志文件路径
        level: 日志级别
        console: 是否输出到控制台
        verbose: 是否详细模式
        
    Returns:
        配置好的日志记录器
    """
    
    # 创建日志记录器
    logger = logging.getLogger(name)
    
    # 如果已经配置过，直接返回
    if logger.handlers:
        return logger
    
    # 设置日志级别
    if verbose:
        level = 'DEBUG'
    logger.setLevel(getattr(logging, level.upper()))
    
    # 创建格式器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台输出
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # 文件输出
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)  # 文件记录所有级别
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def get_project_logger(name: str, verbose: bool = False) -> logging.Logger:
    """
    获取项目标准日志记录器
    
    Args:
        name: 日志记录器名称
        verbose: 是否详细模式
        
    Returns:
        日志记录器
    """
    # 项目根目录
    project_root = Path(__file__).parent.parent.parent
    
    # 日志目录
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)
    
    # 日志文件名（按日期）
    today = datetime.now().strftime("%Y%m%d")
    log_file = log_dir / f"priv_selfcode_{today}.log"
    
    return setup_logger(
        name=name,
        log_file=str(log_file),
        level='DEBUG' if verbose else 'INFO',
        console=True,
        verbose=verbose
    )

class LoggerMixin:
    """日志记录器混入类"""
    
    def __init__(self, logger_name: Optional[str] = None, verbose: bool = False):
        if logger_name is None:
            logger_name = self.__class__.__name__
        self.logger = get_project_logger(logger_name, verbose)
    
    def log_info(self, message: str) -> None:
        """记录信息日志"""
        self.logger.info(message)
    
    def log_error(self, message: str) -> None:
        """记录错误日志"""
        self.logger.error(message)
    
    def log_warning(self, message: str) -> None:
        """记录警告日志"""
        self.logger.warning(message)
    
    def log_debug(self, message: str) -> None:
        """记录调试日志"""
        self.logger.debug(message)
