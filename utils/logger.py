"""
工具类 - 日志配置
"""

import logging
import sys
from datetime import datetime
from pathlib import Path


def setup_logger(name: str = 'astock', level: int = logging.INFO,
                 log_file: str = None, console: bool = True) -> logging.Logger:
    """
    配置日志

    Args:
        name: 日志名称
        level: 日志级别
        log_file: 日志文件路径
        console: 是否输出到控制台

    Returns:
        Logger: 日志对象
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # 清除已有的处理器
    logger.handlers.clear()

    # 日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 控制台处理器
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # 文件处理器
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str = 'astock') -> logging.Logger:
    """获取日志对象"""
    return logging.getLogger(name)


# 默认日志配置
default_logger = setup_logger(
    name='astock',
    level=logging.INFO,
    console=True
)
