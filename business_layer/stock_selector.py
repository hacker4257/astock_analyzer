"""
智能选股模块
多条件筛选：
- PE/PB估值
- ROE成长性
- 技术面信号
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class StockSelector:
    """智能选股器"""

    def __init__(self, data_interface):
        """
        初始化选股器

        Args:
            data_interface: 数据接口实例
        """
        self.data = data_interface

        # 默认筛选条件
        self.default_filters = {
            'pe_min': 0,
            'pe_max': 50,
            'pb_min': 0,
            'pb_max': 10,
            'roe_min': 5,
            'market_cap_min': 10,  # 亿
            'market_cap_max': 10000,  # 亿
            'turnover_rate_min': 1,
            'turnover_rate_max': 20,
            'price_min': 3,
            'price_max': 100
        }

    def select(self, filters: Dict[str, Any] = None, top_n: int = 50) -> pd.DataFrame:
        """
        智能选股

        Args:
            filters: 筛选条件
            top_n: 返回数量

        Returns:
            DataFrame: 选股结果
        """
        if filters is None:
            filters = self.default_filters
        else:
            # 合并默认条件
            filters = {**self.default_filters, **filters}

        logger.info(f"开始智能选股，条件: {filters}")

        # 获取全市场实时行情
        df = self.data.get_realtime_quote()
        if df.empty:
            logger.warning("未获取到行情数据")
            return pd.DataFrame()

        # 应用筛选条件
        result = self._apply_filters(df, filters)

        if result.empty:
            logger.warning("筛选后无符合条件的股票")
            return pd.DataFrame()

        # 计算综合评分
        result = self._calculate_score(result)

        # 排序并返回
        result = result.sort_values('score', ascending=False)
        return result.head(top_n)

    def _apply_filters(self, df: pd.DataFrame, filters: Dict[str, Any]) -> pd.DataFrame:
        """应用筛选条件"""
        result = df.copy()

        # PE筛选
        if 'pe_ttm' in result.columns:
            result['pe_ttm'] = pd.to_numeric(result['pe_ttm'], errors='coerce')
            pe_min = filters.get('pe_min', 0)
            pe_max = filters.get('pe_max', 1000)
            result = result[(result['pe_ttm'] >= pe_min) & (result['pe_ttm'] <= pe_max)]

        # PB筛选
        if 'pb' in result.columns:
            result['pb'] = pd.to_numeric(result['pb'], errors='coerce')
            pb_min = filters.get('pb_min', 0)
            pb_max = filters.get('pb_max', 100)
            result = result[(result['pb'] >= pb_min) & (result['pb'] <= pb_max)]

        # 市值筛选（亿）
        if 'total_mv' in result.columns:
            result['total_mv'] = pd.to_numeric(result['total_mv'], errors='coerce')
            mv_min = filters.get('market_cap_min', 0) * 100000000
            mv_max = filters.get('market_cap_max', float('inf')) * 100000000
            result = result[(result['total_mv'] >= mv_min) & (result['total_mv'] <= mv_max)]

        # 换手率筛选
        if 'turnover_rate' in result.columns:
            result['turnover_rate'] = pd.to_numeric(result['turnover_rate'], errors='coerce')
            tr_min = filters.get('turnover_rate_min', 0)
            tr_max = filters.get('turnover_rate_max', 100)
            result = result[(result['turnover_rate'] >= tr_min) & (result['turnover_rate'] <= tr_max)]

        # 价格筛选
        if 'price' in result.columns:
            result['price'] = pd.to_numeric(result['price'], errors='coerce')
            price_min = filters.get('price_min', 0)
            price_max = filters.get('price_max', float('inf'))
            result = result[(result['price'] >= price_min) & (result['price'] <= price_max)]

        # 排除ST股票
        if 'name' in result.columns and filters.get('exclude_st', True):
            result = result[~result['name'].str.contains('ST|退', na=False)]

        # 排除科创板（688开头）如果需要
        if filters.get('exclude_kcb', False) and 'symbol' in result.columns:
            result = result[~result['symbol'].str.startswith('688')]

        return result

    def _calculate_score(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算综合评分"""
        result = df.copy()
        result['score'] = 50  # 基础分

        # PE评分（越低越好，但不能太低）
        if 'pe_ttm' in result.columns:
            pe = result['pe_ttm']
            pe_score = np.where(
                (pe >= 10) & (pe <= 30), 20,
                np.where((pe >= 5) & (pe < 10), 15,
                np.where((pe > 30) & (pe <= 50), 10, 5))
            )
            result['score'] += pe_score

        # PB评分
        if 'pb' in result.columns:
            pb = result['pb']
            pb_score = np.where(
                (pb >= 1) & (pb <= 3), 15,
                np.where((pb > 3) & (pb <= 5), 10, 5)
            )
            result['score'] += pb_score

        # 涨跌幅评分（适度上涨最好）
        if 'pct_change' in result.columns:
            pct = pd.to_numeric(result['pct_change'], errors='coerce')
            pct_score = np.where(
                (pct >= 2) & (pct <= 5), 15,
                np.where((pct >= 0) & (pct < 2), 10,
                np.where((pct > 5) & (pct <= 9.9), 8, 0))
            )
            result['score'] += pct_score

        return result

    def select_by_strategy(self, strategy: str, top_n: int = 30) -> pd.DataFrame:
        """
        按策略选股

        Args:
            strategy: 策略名称
            top_n: 返回数量

        Returns:
            DataFrame: 选股结果
        """
        strategies = {
            'value': self._strategy_value,        # 价值投资
            'growth': self._strategy_growth,      # 成长股
            'momentum': self._strategy_momentum,  # 动量策略
            'low_pe': self._strategy_low_pe,      # 低PE
            'small_cap': self._strategy_small_cap # 小市值
        }

        if strategy not in strategies:
            logger.warning(f"未知策略: {strategy}")
            return pd.DataFrame()

        return strategies[strategy](top_n)

    def _strategy_value(self, top_n: int) -> pd.DataFrame:
        """价值投资策略"""
        filters = {
            'pe_min': 5,
            'pe_max': 20,
            'pb_min': 0.5,
            'pb_max': 3,
            'market_cap_min': 100,
            'roe_min': 10
        }
        return self.select(filters, top_n)

    def _strategy_growth(self, top_n: int) -> pd.DataFrame:
        """成长股策略"""
        filters = {
            'pe_min': 15,
            'pe_max': 60,
            'market_cap_min': 50,
            'market_cap_max': 500,
            'turnover_rate_min': 3
        }
        return self.select(filters, top_n)

    def _strategy_momentum(self, top_n: int) -> pd.DataFrame:
        """动量策略"""
        df = self.data.get_realtime_quote()
        if df.empty:
            return pd.DataFrame()

        # 筛选涨幅3%-9%的股票
        df['pct_change'] = pd.to_numeric(df['pct_change'], errors='coerce')
        result = df[(df['pct_change'] >= 3) & (df['pct_change'] <= 9.9)]

        # 按涨幅排序
        result = result.sort_values('pct_change', ascending=False)
        return result.head(top_n)

    def _strategy_low_pe(self, top_n: int) -> pd.DataFrame:
        """低PE策略"""
        filters = {
            'pe_min': 3,
            'pe_max': 15,
            'pb_max': 2,
            'market_cap_min': 50
        }
        return self.select(filters, top_n)

    def _strategy_small_cap(self, top_n: int) -> pd.DataFrame:
        """小市值策略"""
        filters = {
            'market_cap_min': 20,
            'market_cap_max': 100,
            'pe_max': 50,
            'turnover_rate_min': 5
        }
        return self.select(filters, top_n)

    def screen_by_technical(self, signal_type: str = 'golden_cross') -> pd.DataFrame:
        """
        技术面筛选

        Args:
            signal_type: 信号类型 (golden_cross/macd_buy/oversold)

        Returns:
            DataFrame: 符合条件的股票
        """
        # 获取股票列表
        stock_list = self.data.get_stock_list()
        if stock_list.empty:
            return pd.DataFrame()

        results = []
        # 限制检查数量，避免请求过多
        sample_stocks = stock_list.head(100)

        for _, row in sample_stocks.iterrows():
            symbol = row.get('symbol', '')
            if not symbol:
                continue

            try:
                signal = self._check_technical_signal(symbol, signal_type)
                if signal:
                    results.append({
                        'symbol': symbol,
                        'name': row.get('name', ''),
                        'signal': signal_type,
                        'strength': signal.get('strength', 0)
                    })
            except Exception as e:
                continue

        return pd.DataFrame(results)

    def _check_technical_signal(self, symbol: str, signal_type: str) -> Optional[Dict]:
        """检查技术信号"""
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d')

        kline = self.data.get_history_kline(symbol, start_date, end_date)
        if kline.empty or len(kline) < 30:
            return None

        close = kline['close'].astype(float)

        if signal_type == 'golden_cross':
            # 金叉：MA5上穿MA10
            ma5 = close.rolling(5).mean()
            ma10 = close.rolling(10).mean()

            if len(ma5) >= 2 and len(ma10) >= 2:
                if ma5.iloc[-1] > ma10.iloc[-1] and ma5.iloc[-2] <= ma10.iloc[-2]:
                    return {'strength': 80}

        elif signal_type == 'oversold':
            # 超卖：RSI < 30
            rsi = self._calculate_rsi(close, 14)
            if rsi is not None and rsi < 30:
                return {'strength': 70}

        return None

    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> Optional[float]:
        """计算RSI"""
        if len(prices) < period + 1:
            return None

        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else None

    def get_available_strategies(self) -> List[Dict[str, str]]:
        """获取可用策略列表"""
        return [
            {'name': 'value', 'description': '价值投资 - 低PE、低PB、高ROE'},
            {'name': 'growth', 'description': '成长股 - 中等PE、中小市值'},
            {'name': 'momentum', 'description': '动量策略 - 当日涨幅3%-9%'},
            {'name': 'low_pe', 'description': '低PE策略 - PE<15'},
            {'name': 'small_cap', 'description': '小市值 - 市值20-100亿'}
        ]
