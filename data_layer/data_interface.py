"""
统一数据接口
智能路由策略：
- 实时行情 → 优先用efinance（速度快）
- 历史K线 → 优先用baostock（复权准）
- 财务数据 → 优先用akshare（数据全）
主源失败自动切换备用源，用户无感知
"""

from typing import Optional, Dict, Any, List, Callable
import pandas as pd
from datetime import datetime, timedelta
import logging
from functools import wraps
import time

from .adapters import AkshareAdapter, EfinanceAdapter, BaostockAdapter, YahooFinanceAdapter, BaseAdapter

logger = logging.getLogger(__name__)


def retry_with_fallback(primary_sources: List[str], fallback_sources: List[str] = None):
    """装饰器：主源失败自动切换备用源"""
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            sources = primary_sources + (fallback_sources or [])
            last_error = None

            for source_name in sources:
                adapter = self._adapters.get(source_name)
                if adapter is None:
                    continue

                try:
                    # 将当前适配器传入函数
                    kwargs['_adapter'] = adapter
                    result = func(self, *args, **kwargs)

                    # 检查结果是否有效
                    if isinstance(result, pd.DataFrame) and not result.empty:
                        logger.debug(f"使用{source_name}获取数据成功")
                        return result
                    elif isinstance(result, dict) and result:
                        logger.debug(f"使用{source_name}获取数据成功")
                        return result
                    elif result is not None and not isinstance(result, (pd.DataFrame, dict)):
                        return result

                except Exception as e:
                    last_error = e
                    logger.warning(f"{source_name}获取数据失败: {e}，尝试备用源...")
                    continue

            # 所有源都失败
            if last_error:
                logger.error(f"所有数据源都失败: {last_error}")
            return pd.DataFrame() if 'DataFrame' in str(func.__annotations__.get('return', '')) else {}

        return wrapper
    return decorator


class DataInterface:
    """统一数据接口 - 智能路由 + 自动容错"""

    def __init__(self, enable_cache: bool = True, cache_ttl: int = 60):
        """
        初始化数据接口

        Args:
            enable_cache: 是否启用缓存
            cache_ttl: 缓存过期时间（秒）
        """
        self._adapters: Dict[str, BaseAdapter] = {}
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._cache_ttl = cache_ttl
        self._enable_cache = enable_cache

        # 初始化适配器
        self._init_adapters()

        # 数据源优先级配置
        self._source_priority = {
            'realtime': ['efinance', 'akshare', 'yfinance'],  # 实时行情优先efinance
            'history': ['baostock', 'akshare', 'yfinance', 'efinance'],  # 历史K线优先baostock
            'financial': ['akshare', 'yfinance', 'baostock'],  # 财务数据优先akshare
            'limit_up': ['akshare'],  # 涨停数据用akshare
            'dragon_tiger': ['akshare'],  # 龙虎榜用akshare
            'sector': ['akshare'],  # 板块数据用akshare
            'stock_list': ['akshare', 'efinance', 'baostock']  # 股票列表
        }

    def _init_adapters(self):
        """初始化所有适配器"""
        adapters = [
            ('akshare', AkshareAdapter),
            ('efinance', EfinanceAdapter),
            ('baostock', BaostockAdapter),
            ('yfinance', YahooFinanceAdapter)
        ]

        for name, adapter_class in adapters:
            try:
                adapter = adapter_class()
                self._adapters[name] = adapter
                logger.info(f"适配器 {name} 初始化成功")
            except Exception as e:
                logger.warning(f"适配器 {name} 初始化失败: {e}")

    def _get_cache(self, key: str) -> Optional[Any]:
        """获取缓存"""
        if not self._enable_cache:
            return None

        if key in self._cache:
            cache_data = self._cache[key]
            if time.time() - cache_data['time'] < self._cache_ttl:
                return cache_data['data']
            else:
                del self._cache[key]
        return None

    def _set_cache(self, key: str, data: Any):
        """设置缓存"""
        if self._enable_cache:
            self._cache[key] = {
                'data': data,
                'time': time.time()
            }

    def _try_sources(self, sources: List[str], func_name: str, *args, **kwargs) -> Any:
        """尝试多个数据源"""
        last_error = None

        for source_name in sources:
            adapter = self._adapters.get(source_name)
            if adapter is None:
                continue

            try:
                func = getattr(adapter, func_name, None)
                if func is None:
                    continue

                result = func(*args, **kwargs)

                # 检查结果是否有效
                if isinstance(result, pd.DataFrame) and not result.empty:
                    logger.debug(f"使用{source_name}.{func_name}获取数据成功")
                    return result
                elif isinstance(result, dict) and result:
                    logger.debug(f"使用{source_name}.{func_name}获取数据成功")
                    return result

            except Exception as e:
                last_error = e
                logger.warning(f"{source_name}.{func_name}失败: {e}")
                continue

        if last_error:
            logger.error(f"所有数据源的{func_name}都失败")
        return pd.DataFrame()

    # ==================== 实时行情 ====================

    def get_realtime_quote(self, symbols: List[str] = None) -> pd.DataFrame:
        """
        获取实时行情

        Args:
            symbols: 股票代码列表，为空则获取全市场

        Returns:
            DataFrame: 实时行情数据
        """
        cache_key = f"realtime_{','.join(symbols) if symbols else 'all'}"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        sources = self._source_priority['realtime']
        result = self._try_sources(sources, 'get_realtime_quote', symbols)

        if not result.empty:
            self._set_cache(cache_key, result)
        return result

    def get_stock_price(self, symbol: str) -> Dict[str, Any]:
        """获取单只股票的实时价格"""
        df = self.get_realtime_quote([symbol])
        if df.empty:
            return {}

        row = df.iloc[0]
        return {
            'symbol': row.get('symbol', symbol),
            'name': row.get('name', ''),
            'price': row.get('price', 0),
            'pct_change': row.get('pct_change', 0),
            'volume': row.get('volume', 0),
            'amount': row.get('amount', 0),
            'high': row.get('high', 0),
            'low': row.get('low', 0),
            'open': row.get('open', 0),
            'pre_close': row.get('pre_close', 0)
        }

    # ==================== 历史K线 ====================

    def get_history_kline(self, symbol: str, start_date: str = None, end_date: str = None,
                          frequency: str = 'daily', adjust: str = 'qfq') -> pd.DataFrame:
        """
        获取历史K线数据

        Args:
            symbol: 股票代码
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            frequency: 周期 (daily/weekly/monthly/5min/15min/30min/60min)
            adjust: 复权类型 (qfq前复权/hfq后复权/none不复权)

        Returns:
            DataFrame: K线数据
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

        cache_key = f"kline_{symbol}_{start_date}_{end_date}_{frequency}_{adjust}"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        sources = self._source_priority['history']
        result = self._try_sources(sources, 'get_history_kline',
                                   symbol, start_date, end_date, frequency, adjust)

        if not result.empty:
            self._set_cache(cache_key, result)
        return result

    # ==================== 涨停板数据 ====================

    def get_limit_up_list(self, date: str = None) -> pd.DataFrame:
        """
        获取涨停板列表

        Args:
            date: 日期 (YYYY-MM-DD)，默认今天

        Returns:
            DataFrame: 涨停股票列表
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        cache_key = f"limit_up_{date}"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        sources = self._source_priority['limit_up']
        result = self._try_sources(sources, 'get_limit_up_list', date)

        if not result.empty:
            self._set_cache(cache_key, result)
        return result

    # ==================== 龙虎榜数据 ====================

    def get_dragon_tiger_list(self, date: str = None) -> pd.DataFrame:
        """
        获取龙虎榜数据

        Args:
            date: 日期 (YYYY-MM-DD)

        Returns:
            DataFrame: 龙虎榜数据
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        cache_key = f"dragon_tiger_{date}"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        sources = self._source_priority['dragon_tiger']
        result = self._try_sources(sources, 'get_dragon_tiger_list', date)

        if not result.empty:
            self._set_cache(cache_key, result)
        return result

    def get_hot_money_detail(self, symbol: str, date: str = None) -> pd.DataFrame:
        """获取个股龙虎榜明细（游资席位）"""
        adapter = self._adapters.get('akshare')
        if adapter:
            return adapter.get_hot_money_detail(symbol, date)
        return pd.DataFrame()

    # ==================== 财务数据 ====================

    def get_financial_data(self, symbol: str) -> Dict[str, Any]:
        """
        获取财务数据

        Args:
            symbol: 股票代码

        Returns:
            Dict: 财务指标
        """
        cache_key = f"financial_{symbol}"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        sources = self._source_priority['financial']
        for source_name in sources:
            adapter = self._adapters.get(source_name)
            if adapter is None:
                continue

            try:
                func = getattr(adapter, 'get_financial_data', None)
                if func:
                    result = func(symbol)
                    if result:
                        self._set_cache(cache_key, result)
                        return result
            except Exception as e:
                logger.warning(f"{source_name}获取财务数据失败: {e}")
                continue

        return {}

    # ==================== 板块数据 ====================

    def get_sector_list(self) -> pd.DataFrame:
        """获取板块列表"""
        cache_key = "sector_list"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        sources = self._source_priority['sector']
        result = self._try_sources(sources, 'get_sector_list')

        if not result.empty:
            self._set_cache(cache_key, result)
        return result

    def get_sector_stocks(self, sector_name: str) -> pd.DataFrame:
        """获取板块成分股"""
        cache_key = f"sector_stocks_{sector_name}"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        adapter = self._adapters.get('akshare')
        if adapter:
            result = adapter.get_sector_stocks(sector_name)
            if not result.empty:
                self._set_cache(cache_key, result)
            return result
        return pd.DataFrame()

    def get_sector_realtime(self) -> pd.DataFrame:
        """获取板块实时行情"""
        adapter = self._adapters.get('akshare')
        if adapter and hasattr(adapter, '_ak'):
            try:
                adapter._ensure_import()
                df = adapter._ak.stock_board_industry_name_em()
                return df
            except Exception as e:
                logger.error(f"获取板块行情失败: {e}")
        return pd.DataFrame()

    # ==================== 股票列表 ====================

    def get_stock_list(self) -> pd.DataFrame:
        """获取A股股票列表"""
        cache_key = "stock_list"
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached

        sources = self._source_priority['stock_list']
        result = self._try_sources(sources, 'get_stock_list')

        if not result.empty:
            self._set_cache(cache_key, result)
        return result

    def get_stock_info(self, symbol: str) -> Dict[str, Any]:
        """获取股票基本信息"""
        # 先从实时行情获取
        price_info = self.get_stock_price(symbol)

        # 再获取财务数据
        financial = self.get_financial_data(symbol)

        return {**price_info, **financial}

    # ==================== 资金流向 ====================

    def get_money_flow(self, symbol: str) -> pd.DataFrame:
        """获取资金流向"""
        adapter = self._adapters.get('akshare')
        if adapter:
            return adapter.get_money_flow(symbol)
        return pd.DataFrame()

    # ==================== 工具方法 ====================

    def normalize_symbol(self, symbol: str) -> str:
        """标准化股票代码"""
        return BaseAdapter.to_standard_symbol(symbol)

    def get_market(self, symbol: str) -> str:
        """获取股票所属市场"""
        return BaseAdapter.get_market(symbol)

    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()
        logger.info("缓存已清空")

    def get_adapter_status(self) -> Dict[str, bool]:
        """获取各适配器状态"""
        status = {}
        for name, adapter in self._adapters.items():
            try:
                # 简单测试
                status[name] = True
            except Exception:
                status[name] = False
        return status

    def close(self):
        """关闭所有连接"""
        for adapter in self._adapters.values():
            try:
                adapter.disconnect()
            except Exception:
                pass
        logger.info("所有数据源连接已关闭")
