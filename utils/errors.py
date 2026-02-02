"""
工具类 - 错误处理
"""

from typing import Optional, Callable, Any
from functools import wraps
import logging
import traceback

logger = logging.getLogger(__name__)


class AStockError(Exception):
    """A股分析系统基础异常"""

    def __init__(self, message: str, code: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.code = code or 'UNKNOWN_ERROR'
        self.details = details or {}

    def __str__(self):
        return f"[{self.code}] {self.message}"


class DataSourceError(AStockError):
    """数据源错误"""

    def __init__(self, message: str, source: str = None, details: dict = None):
        super().__init__(message, 'DATA_SOURCE_ERROR', details)
        self.source = source


class NetworkError(AStockError):
    """网络错误"""

    def __init__(self, message: str, url: str = None, details: dict = None):
        super().__init__(message, 'NETWORK_ERROR', details)
        self.url = url


class ValidationError(AStockError):
    """验证错误"""

    def __init__(self, message: str, field: str = None, details: dict = None):
        super().__init__(message, 'VALIDATION_ERROR', details)
        self.field = field


class ConfigError(AStockError):
    """配置错误"""

    def __init__(self, message: str, key: str = None, details: dict = None):
        super().__init__(message, 'CONFIG_ERROR', details)
        self.key = key


def handle_error(default_return: Any = None, log_error: bool = True,
                 reraise: bool = False, error_types: tuple = (Exception,)):
    """
    错误处理装饰器

    Args:
        default_return: 发生错误时的默认返回值
        log_error: 是否记录错误日志
        reraise: 是否重新抛出异常
        error_types: 要捕获的异常类型

    Returns:
        装饰器函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except error_types as e:
                if log_error:
                    logger.error(f"{func.__name__} 执行失败: {e}")
                    logger.debug(traceback.format_exc())

                if reraise:
                    raise

                return default_return

        return wrapper
    return decorator


def retry(max_attempts: int = 3, delay: float = 1.0,
          backoff: float = 2.0, exceptions: tuple = (Exception,)):
    """
    重试装饰器

    Args:
        max_attempts: 最大重试次数
        delay: 初始延迟时间（秒）
        backoff: 延迟时间的增长倍数
        exceptions: 要重试的异常类型

    Returns:
        装饰器函数
    """
    import time

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None

            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        logger.warning(f"{func.__name__} 第{attempt + 1}次尝试失败: {e}，{current_delay}秒后重试")
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(f"{func.__name__} 所有{max_attempts}次尝试都失败")

            raise last_exception

        return wrapper
    return decorator


class ErrorHandler:
    """错误处理器"""

    def __init__(self):
        self._error_callbacks = []

    def register_callback(self, callback: Callable[[Exception], None]):
        """注册错误回调"""
        self._error_callbacks.append(callback)

    def handle(self, error: Exception, context: str = None):
        """处理错误"""
        error_info = {
            'type': type(error).__name__,
            'message': str(error),
            'context': context,
            'traceback': traceback.format_exc()
        }

        logger.error(f"错误发生 [{context or 'unknown'}]: {error}")

        for callback in self._error_callbacks:
            try:
                callback(error)
            except Exception as e:
                logger.warning(f"错误回调执行失败: {e}")

        return error_info


# 全局错误处理器
error_handler = ErrorHandler()
