"""
数据源适配器模块
统一四大数据源的API差异：
- akshare: "600000"
- efinance: "600000.SH"
- baostock: "sh.600000"
- yfinance: "600000.SS" (雅虎财经)
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import pandas as pd
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class BaseAdapter(ABC):
    """数据源适配器基类"""

    def __init__(self):
        self.name = "base"
        self._connected = False

    @abstractmethod
    def normalize_symbol(self, symbol: str) -> str:
        """将统一格式的股票代码转换为数据源格式"""
        pass

    @abstractmethod
    def denormalize_symbol(self, symbol: str) -> str:
        """将数据源格式的股票代码转换为统一格式"""
        pass

    @staticmethod
    def to_standard_symbol(symbol: str) -> str:
        """将任意格式转换为标准格式 (600000)"""
        symbol = symbol.strip().upper()
        # 处理 600000.SH 格式
        if '.' in symbol:
            symbol = symbol.split('.')[0]
        # 处理 sh.600000 格式
        if symbol.startswith('SH.') or symbol.startswith('SZ.'):
            symbol = symbol[3:]
        # 处理 sh600000 格式
        if symbol.startswith('SH') or symbol.startswith('SZ'):
            if len(symbol) > 2 and symbol[2:].isdigit():
                symbol = symbol[2:]
        return symbol

    @staticmethod
    def get_market(symbol: str) -> str:
        """根据股票代码判断市场"""
        code = BaseAdapter.to_standard_symbol(symbol)
        if code.startswith(('6', '9')):
            return 'SH'
        elif code.startswith(('0', '2', '3')):
            return 'SZ'
        elif code.startswith('4') or code.startswith('8'):
            return 'BJ'
        return 'SH'

    def connect(self) -> bool:
        """连接数据源"""
        self._connected = True
        return True

    def disconnect(self):
        """断开连接"""
        self._connected = False

    @abstractmethod
    def get_realtime_quote(self, symbols: List[str]) -> pd.DataFrame:
        """获取实时行情"""
        pass

    @abstractmethod
    def get_history_kline(self, symbol: str, start_date: str, end_date: str,
                          frequency: str = 'daily', adjust: str = 'qfq') -> pd.DataFrame:
        """获取历史K线"""
        pass

    @abstractmethod
    def get_stock_list(self) -> pd.DataFrame:
        """获取股票列表"""
        pass


class AkshareAdapter(BaseAdapter):
    """Akshare数据源适配器 - 财务数据最全"""

    def __init__(self):
        super().__init__()
        self.name = "akshare"
        self._ak = None

    def _ensure_import(self):
        if self._ak is None:
            try:
                import akshare as ak
                self._ak = ak
            except ImportError:
                raise ImportError("请安装akshare: pip install akshare")

    def normalize_symbol(self, symbol: str) -> str:
        """akshare使用纯数字格式: 600000"""
        return self.to_standard_symbol(symbol)

    def denormalize_symbol(self, symbol: str) -> str:
        """从akshare格式转换回标准格式"""
        return symbol

    def get_realtime_quote(self, symbols: List[str]) -> pd.DataFrame:
        """获取实时行情"""
        self._ensure_import()
        try:
            df = self._ak.stock_zh_a_spot_em()
            if df.empty:
                return pd.DataFrame()

            # 标准化列名
            df = df.rename(columns={
                '代码': 'symbol',
                '名称': 'name',
                '最新价': 'price',
                '涨跌幅': 'pct_change',
                '涨跌额': 'change',
                '成交量': 'volume',
                '成交额': 'amount',
                '振幅': 'amplitude',
                '最高': 'high',
                '最低': 'low',
                '今开': 'open',
                '昨收': 'pre_close',
                '量比': 'volume_ratio',
                '换手率': 'turnover_rate',
                '市盈率-动态': 'pe_ttm',
                '市净率': 'pb',
                '总市值': 'total_mv',
                '流通市值': 'circ_mv'
            })

            # 筛选指定股票
            if symbols:
                std_symbols = [self.to_standard_symbol(s) for s in symbols]
                df = df[df['symbol'].isin(std_symbols)]

            return df
        except Exception as e:
            logger.error(f"Akshare获取实时行情失败: {e}")
            return pd.DataFrame()

    def get_history_kline(self, symbol: str, start_date: str, end_date: str,
                          frequency: str = 'daily', adjust: str = 'qfq') -> pd.DataFrame:
        """获取历史K线"""
        self._ensure_import()
        try:
            code = self.normalize_symbol(symbol)

            # 复权类型映射
            adjust_map = {'qfq': 'qfq', 'hfq': 'hfq', 'none': ''}
            adj = adjust_map.get(adjust, 'qfq')

            # 周期映射
            period_map = {'daily': 'daily', 'weekly': 'weekly', 'monthly': 'monthly'}
            period = period_map.get(frequency, 'daily')

            df = self._ak.stock_zh_a_hist(
                symbol=code,
                period=period,
                start_date=start_date.replace('-', ''),
                end_date=end_date.replace('-', ''),
                adjust=adj
            )

            if df.empty:
                return pd.DataFrame()

            # 标准化列名
            df = df.rename(columns={
                '日期': 'date',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'amount',
                '振幅': 'amplitude',
                '涨跌幅': 'pct_change',
                '涨跌额': 'change',
                '换手率': 'turnover_rate'
            })

            df['symbol'] = self.to_standard_symbol(symbol)
            return df
        except Exception as e:
            logger.error(f"Akshare获取历史K线失败: {e}")
            return pd.DataFrame()

    def get_stock_list(self) -> pd.DataFrame:
        """获取A股股票列表"""
        self._ensure_import()
        try:
            df = self._ak.stock_info_a_code_name()
            df = df.rename(columns={'code': 'symbol', 'name': 'name'})
            return df
        except Exception as e:
            logger.error(f"Akshare获取股票列表失败: {e}")
            return pd.DataFrame()

    def get_limit_up_list(self, date: str = None) -> pd.DataFrame:
        """获取涨停板数据"""
        self._ensure_import()
        try:
            if date is None:
                date = datetime.now().strftime('%Y%m%d')
            else:
                date = date.replace('-', '')

            df = self._ak.stock_zt_pool_em(date=date)
            if df.empty:
                return pd.DataFrame()

            df = df.rename(columns={
                '代码': 'symbol',
                '名称': 'name',
                '涨跌幅': 'pct_change',
                '最新价': 'price',
                '成交额': 'amount',
                '流通市值': 'circ_mv',
                '总市值': 'total_mv',
                '换手率': 'turnover_rate',
                '封板资金': 'seal_amount',
                '首次封板时间': 'first_seal_time',
                '最后封板时间': 'last_seal_time',
                '炸板次数': 'open_times',
                '涨停统计': 'limit_up_stats',
                '连板数': 'continuous_limit',
                '所属行业': 'industry'
            })
            return df
        except Exception as e:
            logger.error(f"Akshare获取涨停板数据失败: {e}")
            return pd.DataFrame()

    def get_dragon_tiger_list(self, date: str = None) -> pd.DataFrame:
        """获取龙虎榜数据"""
        self._ensure_import()
        try:
            if date is None:
                date = datetime.now().strftime('%Y%m%d')
            else:
                date = date.replace('-', '')

            df = self._ak.stock_lhb_detail_em(
                start_date=date,
                end_date=date
            )
            if df.empty:
                return pd.DataFrame()

            df = df.rename(columns={
                '代码': 'symbol',
                '名称': 'name',
                '上榜日期': 'date',
                '收盘价': 'close',
                '涨跌幅': 'pct_change',
                '龙虎榜净买额': 'net_buy',
                '龙虎榜买入额': 'buy_amount',
                '龙虎榜卖出额': 'sell_amount',
                '龙虎榜成交额': 'lhb_amount',
                '市场总成交额': 'total_amount',
                '净买额占总成交比': 'net_buy_ratio',
                '成交额占总成交比': 'amount_ratio',
                '换手率': 'turnover_rate',
                '流通市值': 'circ_mv',
                '上榜原因': 'reason'
            })
            return df
        except Exception as e:
            logger.error(f"Akshare获取龙虎榜数据失败: {e}")
            return pd.DataFrame()

    def get_hot_money_detail(self, symbol: str, date: str = None) -> pd.DataFrame:
        """获取个股龙虎榜明细（游资席位）"""
        self._ensure_import()
        try:
            code = self.normalize_symbol(symbol)
            df = self._ak.stock_lhb_stock_statistic_em(symbol=code)
            return df
        except Exception as e:
            logger.error(f"Akshare获取游资明细失败: {e}")
            return pd.DataFrame()

    def get_financial_data(self, symbol: str) -> Dict[str, Any]:
        """获取财务数据"""
        self._ensure_import()
        try:
            code = self.normalize_symbol(symbol)

            # 获取主要财务指标
            df = self._ak.stock_financial_analysis_indicator(symbol=code)
            if df.empty:
                return {}

            latest = df.iloc[0].to_dict()
            return {
                'roe': latest.get('净资产收益率(%)', 0),
                'roa': latest.get('总资产收益率(%)', 0),
                'gross_margin': latest.get('销售毛利率(%)', 0),
                'net_margin': latest.get('销售净利率(%)', 0),
                'debt_ratio': latest.get('资产负债率(%)', 0),
                'current_ratio': latest.get('流动比率', 0),
                'quick_ratio': latest.get('速动比率', 0)
            }
        except Exception as e:
            logger.error(f"Akshare获取财务数据失败: {e}")
            return {}

    def get_sector_list(self) -> pd.DataFrame:
        """获取板块列表"""
        self._ensure_import()
        try:
            df = self._ak.stock_board_industry_name_em()
            df = df.rename(columns={
                '板块名称': 'name',
                '板块代码': 'code'
            })
            return df
        except Exception as e:
            logger.error(f"Akshare获取板块列表失败: {e}")
            return pd.DataFrame()

    def get_sector_stocks(self, sector_name: str) -> pd.DataFrame:
        """获取板块成分股"""
        self._ensure_import()
        try:
            df = self._ak.stock_board_industry_cons_em(symbol=sector_name)
            df = df.rename(columns={
                '代码': 'symbol',
                '名称': 'name',
                '最新价': 'price',
                '涨跌幅': 'pct_change'
            })
            return df
        except Exception as e:
            logger.error(f"Akshare获取板块成分股失败: {e}")
            return pd.DataFrame()

    def get_money_flow(self, symbol: str) -> pd.DataFrame:
        """获取资金流向"""
        self._ensure_import()
        try:
            code = self.normalize_symbol(symbol)
            df = self._ak.stock_individual_fund_flow(stock=code, market="sh" if code.startswith('6') else "sz")
            return df
        except Exception as e:
            logger.error(f"Akshare获取资金流向失败: {e}")
            return pd.DataFrame()


class EfinanceAdapter(BaseAdapter):
    """Efinance数据源适配器 - 实时行情最快"""

    def __init__(self):
        super().__init__()
        self.name = "efinance"
        self._ef = None

    def _ensure_import(self):
        if self._ef is None:
            try:
                import efinance as ef
                self._ef = ef
            except ImportError:
                raise ImportError("请安装efinance: pip install efinance")

    def normalize_symbol(self, symbol: str) -> str:
        """efinance使用 600000.SH 格式"""
        code = self.to_standard_symbol(symbol)
        market = self.get_market(code)
        return f"{code}.{market}"

    def denormalize_symbol(self, symbol: str) -> str:
        """从efinance格式转换回标准格式"""
        if '.' in symbol:
            return symbol.split('.')[0]
        return symbol

    def get_realtime_quote(self, symbols: List[str]) -> pd.DataFrame:
        """获取实时行情 - efinance速度最快"""
        self._ensure_import()
        try:
            if symbols:
                # 使用get_realtime_quotes获取全市场，然后筛选
                df = self._ef.stock.get_realtime_quotes()
            else:
                df = self._ef.stock.get_realtime_quotes()

            # 检查返回类型
            if df is None:
                return pd.DataFrame()
            if isinstance(df, dict):
                df = pd.DataFrame(df)
            if not isinstance(df, pd.DataFrame):
                return pd.DataFrame()
            if df.empty:
                return pd.DataFrame()

            # 标准化列名
            df = df.rename(columns={
                '股票代码': 'symbol',
                '股票名称': 'name',
                '最新价': 'price',
                '涨跌幅': 'pct_change',
                '涨跌额': 'change',
                '成交量': 'volume',
                '成交额': 'amount',
                '最高': 'high',
                '最低': 'low',
                '今开': 'open',
                '昨收': 'pre_close',
                '换手率': 'turnover_rate',
                '量比': 'volume_ratio'
            })

            # 标准化股票代码
            if 'symbol' in df.columns:
                df['symbol'] = df['symbol'].apply(self.denormalize_symbol)

            # 筛选指定股票
            if symbols:
                std_symbols = [self.to_standard_symbol(s) for s in symbols]
                df = df[df['symbol'].isin(std_symbols)]

            return df
        except Exception as e:
            logger.error(f"Efinance获取实时行情失败: {e}")
            return pd.DataFrame()

    def get_history_kline(self, symbol: str, start_date: str, end_date: str,
                          frequency: str = 'daily', adjust: str = 'qfq') -> pd.DataFrame:
        """获取历史K线"""
        self._ensure_import()
        try:
            ef_symbol = self.normalize_symbol(symbol)

            # 周期映射
            klt_map = {'daily': 101, 'weekly': 102, 'monthly': 103,
                       '1min': 1, '5min': 5, '15min': 15, '30min': 30, '60min': 60}
            klt = klt_map.get(frequency, 101)

            # 复权映射
            fqt_map = {'qfq': 1, 'hfq': 2, 'none': 0}
            fqt = fqt_map.get(adjust, 1)

            df = self._ef.stock.get_quote_history(
                ef_symbol,
                beg=start_date.replace('-', ''),
                end=end_date.replace('-', ''),
                klt=klt,
                fqt=fqt
            )

            if df.empty:
                return pd.DataFrame()

            # 标准化列名
            df = df.rename(columns={
                '日期': 'date',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'amount',
                '振幅': 'amplitude',
                '涨跌幅': 'pct_change',
                '涨跌额': 'change',
                '换手率': 'turnover_rate'
            })

            df['symbol'] = self.to_standard_symbol(symbol)
            return df
        except Exception as e:
            logger.error(f"Efinance获取历史K线失败: {e}")
            return pd.DataFrame()

    def get_stock_list(self) -> pd.DataFrame:
        """获取股票列表"""
        self._ensure_import()
        try:
            df = self._ef.stock.get_realtime_quotes()
            df = df[['股票代码', '股票名称']].rename(columns={
                '股票代码': 'symbol',
                '股票名称': 'name'
            })
            df['symbol'] = df['symbol'].apply(self.denormalize_symbol)
            return df
        except Exception as e:
            logger.error(f"Efinance获取股票列表失败: {e}")
            return pd.DataFrame()

    def get_bill_data(self, symbol: str) -> pd.DataFrame:
        """获取单子流入数据"""
        self._ensure_import()
        try:
            ef_symbol = self.normalize_symbol(symbol)
            df = self._ef.stock.get_today_bill(ef_symbol)
            return df
        except Exception as e:
            logger.error(f"Efinance获取单子数据失败: {e}")
            return pd.DataFrame()


class BaostockAdapter(BaseAdapter):
    """Baostock数据源适配器 - 历史数据复权最准"""

    def __init__(self):
        super().__init__()
        self.name = "baostock"
        self._bs = None
        self._logged_in = False

    def _ensure_import(self):
        if self._bs is None:
            try:
                import baostock as bs
                self._bs = bs
            except ImportError:
                raise ImportError("请安装baostock: pip install baostock")

    def connect(self) -> bool:
        """登录baostock"""
        self._ensure_import()
        if not self._logged_in:
            lg = self._bs.login()
            if lg.error_code == '0':
                self._logged_in = True
                self._connected = True
                return True
            else:
                logger.error(f"Baostock登录失败: {lg.error_msg}")
                return False
        return True

    def disconnect(self):
        """登出baostock"""
        if self._logged_in and self._bs:
            self._bs.logout()
            self._logged_in = False
            self._connected = False

    def normalize_symbol(self, symbol: str) -> str:
        """baostock使用 sh.600000 格式"""
        code = self.to_standard_symbol(symbol)
        market = self.get_market(code).lower()
        return f"{market}.{code}"

    def denormalize_symbol(self, symbol: str) -> str:
        """从baostock格式转换回标准格式"""
        if '.' in symbol:
            parts = symbol.split('.')
            if len(parts) == 2:
                return parts[1]
        return symbol

    def get_realtime_quote(self, symbols: List[str]) -> pd.DataFrame:
        """获取实时行情 - baostock不支持实时行情，返回空"""
        logger.warning("Baostock不支持实时行情，请使用其他数据源")
        return pd.DataFrame()

    def get_history_kline(self, symbol: str, start_date: str, end_date: str,
                          frequency: str = 'daily', adjust: str = 'qfq') -> pd.DataFrame:
        """获取历史K线 - baostock复权数据最准"""
        self._ensure_import()
        if not self.connect():
            return pd.DataFrame()

        try:
            bs_symbol = self.normalize_symbol(symbol)

            # 周期映射
            freq_map = {'daily': 'd', 'weekly': 'w', 'monthly': 'm',
                        '5min': '5', '15min': '15', '30min': '30', '60min': '60'}
            freq = freq_map.get(frequency, 'd')

            # 复权映射
            adjust_map = {'qfq': '2', 'hfq': '1', 'none': '3'}
            adj = adjust_map.get(adjust, '2')

            rs = self._bs.query_history_k_data_plus(
                bs_symbol,
                "date,code,open,high,low,close,volume,amount,adjustflag,turn,pctChg",
                start_date=start_date,
                end_date=end_date,
                frequency=freq,
                adjustflag=adj
            )

            data_list = []
            while (rs.error_code == '0') and rs.next():
                data_list.append(rs.get_row_data())

            if not data_list:
                return pd.DataFrame()

            df = pd.DataFrame(data_list, columns=rs.fields)

            # 标准化列名
            df = df.rename(columns={
                'date': 'date',
                'code': 'symbol',
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'close': 'close',
                'volume': 'volume',
                'amount': 'amount',
                'turn': 'turnover_rate',
                'pctChg': 'pct_change'
            })

            # 转换数据类型
            numeric_cols = ['open', 'high', 'low', 'close', 'volume', 'amount', 'turnover_rate', 'pct_change']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            df['symbol'] = self.to_standard_symbol(symbol)
            return df
        except Exception as e:
            logger.error(f"Baostock获取历史K线失败: {e}")
            return pd.DataFrame()

    def get_stock_list(self) -> pd.DataFrame:
        """获取股票列表"""
        self._ensure_import()
        if not self.connect():
            return pd.DataFrame()

        try:
            today = datetime.now().strftime('%Y-%m-%d')
            rs = self._bs.query_all_stock(day=today)

            data_list = []
            while (rs.error_code == '0') and rs.next():
                data_list.append(rs.get_row_data())

            if not data_list:
                return pd.DataFrame()

            df = pd.DataFrame(data_list, columns=rs.fields)
            df = df.rename(columns={
                'code': 'symbol',
                'code_name': 'name'
            })
            df['symbol'] = df['symbol'].apply(self.denormalize_symbol)

            # 只保留A股
            df = df[df['symbol'].str.match(r'^[036]\d{5}$')]
            return df
        except Exception as e:
            logger.error(f"Baostock获取股票列表失败: {e}")
            return pd.DataFrame()

    def get_stock_basic(self, symbol: str) -> Dict[str, Any]:
        """获取股票基本信息"""
        self._ensure_import()
        if not self.connect():
            return

        try:
            bs_symbol = self.normalize_symbol(symbol)
            rs = self._bs.query_stock_basic(code=bs_symbol)

            if rs.error_code == '0' and rs.next():
                data = rs.get_row_data()
                fields = rs.fields
                return dict(zip(fields, data))
            return {}
        except Exception as e:
            logger.error(f"Baostock获取股票基本信息失败: {e}")
            return {}

    def get_profit_data(self, symbol: str, year: int = None, quarter: int = None) -> pd.DataFrame:
        """获取盈利能力数据"""
        self._ensure_import()
        if not self.connect():
            return pd.DataFrame()

        try:
            bs_symbol = self.normalize_symbol(symbol)
            if year is None:
                year = datetime.now().year
            if quarter is None:
                quarter = (datetime.now().month - 1) // 3 or 4

            rs = self._bs.query_profit_data(code=bs_symbol, year=year, quarter=quarter)

            data_list = []
            while (rs.error_code == '0') and rs.next():
                data_list.append(rs.get_row_data())

            if not data_list:
                return pd.DataFrame()

            return pd.DataFrame(data_list, columns=rs.fields)
        except Exception as e:
            logger.error(f"Baostock获取盈利数据失败: {e}")
            return pd.DataFrame()


class YahooFinanceAdapter(BaseAdapter):
    """Yahoo Finance数据源适配器 - 国际数据源，稳定可靠"""

    def __init__(self):
        super().__init__()
        self.name = "yfinance"
        self._yf = None
        self._last_request_time = 0
        self._min_interval = 0.5  # 最小请求间隔（秒）

    def _ensure_import(self):
        if self._yf is None:
            try:
                import yfinance as yf
                self._yf = yf
            except ImportError:
                raise ImportError("请安装yfinance: pip install yfinance")

    def _rate_limit(self):
        """请求频率限制"""
        import time
        current_time = time.time()
        elapsed = current_time - self._last_request_time
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_request_time = time.time()

    def normalize_symbol(self, symbol: str) -> str:
        """
        yfinance使用 600000.SS (上海) 或 000001.SZ (深圳) 格式
        """
        code = self.to_standard_symbol(symbol)
        market = self.get_market(code)
        if market == 'SH':
            return f"{code}.SS"
        elif market == 'SZ':
            return f"{code}.SZ"
        else:
            return f"{code}.SS"  # 默认上海

    def denormalize_symbol(self, symbol: str) -> str:
        """从yfinance格式转换回标准格式"""
        if '.' in symbol:
            return symbol.split('.')[0]
        return symbol

    def get_realtime_quote(self, symbols: List[str]) -> pd.DataFrame:
        """获取实时行情 - 使用download方法更稳定"""
        self._ensure_import()
        try:
            if not symbols:
                logger.warning("Yahoo Finance需要指定股票代码")
                return pd.DataFrame()

            self._rate_limit()

            yf_symbols = [self.normalize_symbol(s) for s in symbols]
            results = []

            # 使用download获取最近数据
            try:
                df = self._yf.download(
                    yf_symbols,
                    period="5d",
                    interval="1d",
                    progress=False,
                    show_errors=False
                )

                if df.empty:
                    return pd.DataFrame()

                # 处理单只股票和多只股票的情况
                if len(yf_symbols) == 1:
                    if not df.empty:
                        latest = df.iloc[-1]
                        prev = df.iloc[-2] if len(df) > 1 else df.iloc[-1]
                        pct_change = ((latest['Close'] - prev['Close']) / prev['Close'] * 100) if prev['Close'] else 0

                        results.append({
                            'symbol': self.to_standard_symbol(symbols[0]),
                            'name': symbols[0],
                            'price': float(latest['Close']),
                            'pct_change': float(pct_change),
                            'volume': int(latest['Volume']),
                            'high': float(latest['High']),
                            'low': float(latest['Low']),
                            'open': float(latest['Open']),
                            'pre_close': float(prev['Close']),
                        })
                else:
                    for i, yf_symbol in enumerate(yf_symbols):
                        try:
                            if yf_symbol in df['Close'].columns:
                                close_data = df['Close'][yf_symbol]
                                if not close_data.empty:
                                    latest_close = close_data.iloc[-1]
                                    prev_close = close_data.iloc[-2] if len(close_data) > 1 else latest_close
                                    pct_change = ((latest_close - prev_close) / prev_close * 100) if prev_close else 0

                                    results.append({
                                        'symbol': self.to_standard_symbol(symbols[i]),
                                        'name': symbols[i],
                                        'price': float(latest_close),
                                        'pct_change': float(pct_change),
                                        'volume': int(df['Volume'][yf_symbol].iloc[-1]),
                                        'high': float(df['High'][yf_symbol].iloc[-1]),
                                        'low': float(df['Low'][yf_symbol].iloc[-1]),
                                        'open': float(df['Open'][yf_symbol].iloc[-1]),
                                        'pre_close': float(prev_close),
                                    })
                        except Exception as e:
                            logger.warning(f"处理{yf_symbol}数据失败: {e}")
                            continue

            except Exception as e:
                logger.warning(f"Yahoo Finance download失败: {e}")

            return pd.DataFrame(results) if results else pd.DataFrame()

        except Exception as e:
            logger.error(f"Yahoo Finance获取实时行情失败: {e}")
            return pd.DataFrame()

    def get_history_kline(self, symbol: str, start_date: str, end_date: str,
                          frequency: str = 'daily', adjust: str = 'qfq') -> pd.DataFrame:
        """获取历史K线 - Yahoo Finance数据稳定"""
        self._ensure_import()
        try:
            yf_symbol = self.normalize_symbol(symbol)

            # 周期映射
            interval_map = {
                'daily': '1d',
                'weekly': '1wk',
                'monthly': '1mo',
                '1min': '1m',
                '5min': '5m',
                '15min': '15m',
                '30min': '30m',
                '60min': '1h'
            }
            interval = interval_map.get(frequency, '1d')

            ticker = self._yf.Ticker(yf_symbol)

            # Yahoo Finance默认返回复权数据
            # auto_adjust=True 返回前复权数据
            df = ticker.history(
                start=start_date,
                end=end_date,
                interval=interval,
                auto_adjust=(adjust == 'qfq')
            )

            if df.empty:
                return pd.DataFrame()

            # 重置索引，将日期变为列
            df = df.reset_index()

            # 标准化列名
            df = df.rename(columns={
                'Date': 'date',
                'Datetime': 'date',
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume',
                'Dividends': 'dividends',
                'Stock Splits': 'splits'
            })

            # 计算涨跌幅
            if 'close' in df.columns and len(df) > 1:
                df['pct_change'] = df['close'].pct_change() * 100

            df['symbol'] = self.to_standard_symbol(symbol)

            # 格式化日期
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')

            return df

        except Exception as e:
            logger.error(f"Yahoo Finance获取历史K线失败: {e}")
            return pd.DataFrame()

    def get_stock_list(self) -> pd.DataFrame:
        """获取股票列表 - Yahoo Finance不直接支持，返回空"""
        logger.warning("Yahoo Finance不支持获取A股列表，请使用其他数据源")
        return pd.DataFrame()

    def get_stock_info(self, symbol: str) -> Dict[str, Any]:
        """获取股票详细信息"""
        self._ensure_import()
        try:
            yf_symbol = self.normalize_symbol(symbol)
            ticker = self._yf.Ticker(yf_symbol)
            info = ticker.info

            return {
                'symbol': self.to_standard_symbol(symbol),
                'name': info.get('shortName', info.get('longName', '')),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'pb_ratio': info.get('priceToBook', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'eps': info.get('trailingEps', 0),
                'beta': info.get('beta', 0),
                '52_week_high': info.get('fiftyTwoWeekHigh', 0),
                '52_week_low': info.get('fiftyTwoWeekLow', 0),
                'avg_volume': info.get('averageVolume', 0),
                'description': info.get('longBusinessSummary', '')
            }
        except Exception as e:
            logger.error(f"Yahoo Finance获取股票信息失败: {e}")
            return {}

    def get_financial_data(self, symbol: str) -> Dict[str, Any]:
        """获取财务数据"""
        self._ensure_import()
        try:
            yf_symbol = self.normalize_symbol(symbol)
            ticker = self._yf.Ticker(yf_symbol)
            info = ticker.info

            return {
                'roe': info.get('returnOnEquity', 0) * 100 if info.get('returnOnEquity') else 0,
                'roa': info.get('returnOnAssets', 0) * 100 if info.get('returnOnAssets') else 0,
                'gross_margin': info.get('grossMargins', 0) * 100 if info.get('grossMargins') else 0,
                'net_margin': info.get('profitMargins', 0) * 100 if info.get('profitMargins') else 0,
                'debt_ratio': info.get('debtToEquity', 0),
                'current_ratio': info.get('currentRatio', 0),
                'quick_ratio': info.get('quickRatio', 0),
                'revenue': info.get('totalRevenue', 0),
                'net_income': info.get('netIncomeToCommon', 0),
                'free_cash_flow': info.get('freeCashflow', 0)
            }
        except Exception as e:
            logger.error(f"Yahoo Finance获取财务数据失败: {e}")
            return {}

