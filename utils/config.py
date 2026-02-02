"""
工具类 - 配置管理
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class Config:
    """配置管理器"""

    DEFAULT_CONFIG = {
        # 数据源配置
        'data_sources': {
            'primary': 'akshare',
            'fallback': ['efinance', 'baostock'],
            'cache_ttl': 60,  # 缓存过期时间（秒）
            'enable_cache': True
        },

        # 选股配置
        'stock_filter': {
            'pe_min': 0,
            'pe_max': 50,
            'pb_min': 0,
            'pb_max': 10,
            'market_cap_min': 10,  # 亿
            'market_cap_max': 10000,
            'exclude_st': True,
            'exclude_kcb': False  # 是否排除科创板
        },

        # 涨停预测配置
        'limit_up': {
            'weights': {
                'price_change': 30,
                'volume_ratio': 25,
                'turnover_rate': 20,
                'seal_amount': 15,
                'technical': 10
            }
        },

        # 风险预警配置
        'risk_warning': {
            'high_risk_threshold': 60,
            'medium_risk_threshold': 40
        },

        # 显示配置
        'display': {
            'max_rows': 50,
            'decimal_places': 2,
            'use_color': True
        },

        # 交易配置
        'trading': {
            'stop_loss_pct': 5,  # 止损比例
            'take_profit_pct': 10,  # 止盈比例
            'max_position_pct': 20  # 单只股票最大仓位
        }
    }

    def __init__(self, config_file: str = None):
        """
        初始化配置管理器

        Args:
            config_file: 配置文件路径
        """
        self._config = self.DEFAULT_CONFIG.copy()
        self._config_file = config_file

        if config_file:
            self.load(config_file)

    def load(self, config_file: str) -> bool:
        """
        加载配置文件

        Args:
            config_file: 配置文件路径

        Returns:
            bool: 是否加载成功
        """
        try:
            path = Path(config_file)
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    self._merge_config(user_config)
                logger.info(f"配置文件加载成功: {config_file}")
                return True
            else:
                logger.warning(f"配置文件不存在: {config_file}")
                return False
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return False

    def save(self, config_file: str = None) -> bool:
        """
        保存配置文件

        Args:
            config_file: 配置文件路径

        Returns:
            bool: 是否保存成功
        """
        try:
            path = Path(config_file or self._config_file)
            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, ensure_ascii=False, indent=2)

            logger.info(f"配置文件保存成功: {path}")
            return True
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
            return False

    def _merge_config(self, user_config: Dict[str, Any]):
        """合并用户配置"""
        def merge(base: dict, update: dict):
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    merge(base[key], value)
                else:
                    base[key] = value

        merge(self._config, user_config)

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项

        Args:
            key: 配置键，支持点号分隔的路径，如 'data_sources.primary'
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """
        设置配置项

        Args:
            key: 配置键
            value: 配置值
        """
        keys = key.split('.')
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def get_all(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self._config.copy()

    def reset(self):
        """重置为默认配置"""
        self._config = self.DEFAULT_CONFIG.copy()

    def __getitem__(self, key: str) -> Any:
        return self.get(key)

    def __setitem__(self, key: str, value: Any):
        self.set(key, value)


# 全局配置实例
config = Config()
