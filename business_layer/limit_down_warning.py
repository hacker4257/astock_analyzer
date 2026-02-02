"""
跌停预警模块
暴跌前的信号：
- 质押率风险
- 负面新闻
- 技术面破位
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class LimitDownWarning:
    """跌停预警器"""

    def __init__(self, data_interface):
        """
        初始化跌停预警器

        Args:
            data_interface: 数据接口实例
        """
        self.data = data_interface

        # 风险权重
        self.risk_weights = {
            'technical': 30,    # 技术面风险
            'valuation': 25,    # 估值风险
            'capital': 25,      # 资金面风险
            'fundamental': 20   # 基本面风险
        }

    def analyze(self, symbol: str) -> Dict[str, Any]:
        """
        分析跌停风险

        Args:
            symbol: 股票代码

        Returns:
            Dict: 风险分析结果
        """
        logger.info(f"分析跌停风险: {symbol}")

        result = {
            'symbol': symbol,
            'name': '',
            'price': 0,
            'risk_scores': {},
            'total_risk': 0,
            'risk_level': '',
            'warnings': [],
            'suggestions': []
        }

        # 获取实时行情
        price_info = self.data.get_stock_price(symbol)
        if not price_info:
            logger.warning(f"无法获取{symbol}的行情数据")
            return result

        result['name'] = price_info.get('name', '')
        result['price'] = price_info.get('price', 0)

        # 计算各维度风险
        tech_risk, tech_warnings = self._analyze_technical_risk(symbol)
        valuation_risk, valuation_warnings = self._analyze_valuation_risk(symbol, price_info)
        capital_risk, capital_warnings = self._analyze_capital_risk(symbol, price_info)
        fundamental_risk, fundamental_warnings = self._analyze_fundamental_risk(symbol)

        result['risk_scores'] = {
            'technical': tech_risk,
            'valuation': valuation_risk,
            'capital': capital_risk,
            'fundamental': fundamental_risk
        }

        # 计算总风险
        total_risk = (
            tech_risk * self.risk_weights['technical'] / 100 +
            valuation_risk * self.risk_weights['valuation'] / 100 +
            capital_risk * self.risk_weights['capital'] / 100 +
            fundamental_risk * self.risk_weights['fundamental'] / 100
        )
        result['total_risk'] = round(total_risk, 2)

        # 汇总警告
        result['warnings'] = tech_warnings + valuation_warnings + capital_warnings + fundamental_warnings

        # 风险等级
        result['risk_level'] = self._get_risk_level(total_risk)

        # 建议
        result['suggestions'] = self._generate_suggestions(total_risk, result['warnings'])

        return result

    def _analyze_technical_risk(self, symbol: str) -> tuple:
        """分析技术面风险"""
        risk = 30  # 基础风险
        warnings = []

        try:
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=120)).strftime('%Y-%m-%d')

            kline = self.data.get_history_kline(symbol, start_date, end_date)
            if kline.empty or len(kline) < 30:
                return risk, ['数据不足']

            close = kline['close'].astype(float)
            high = kline['high'].astype(float)
            low = kline['low'].astype(float)

            # 1. 均线空头排列
            ma5 = close.rolling(5).mean().iloc[-1]
            ma10 = close.rolling(10).mean().iloc[-1]
            ma20 = close.rolling(20).mean().iloc[-1]
            ma60 = close.rolling(60).mean().iloc[-1] if len(close) >= 60 else ma20

            if ma5 < ma10 < ma20:
                risk += 25
                warnings.append('均线空头排列，下跌趋势明显')
            elif close.iloc[-1] < ma20:
                risk += 15
                warnings.append('股价跌破20日均线')

            # 2. 破位风险
            support_20 = low.rolling(20).min().iloc[-1]
            if close.iloc[-1] <= support_20 * 1.02:
                risk += 20
                warnings.append(f'接近或跌破20日支撑位{support_20:.2f}')

            # 3. 连续下跌
            recent_5 = close.tail(5)
            down_days = sum(recent_5.diff().dropna() < 0)
            if down_days >= 4:
                risk += 15
                warnings.append(f'近5日有{down_days}天下跌')

            # 4. RSI超卖但继续下跌
            rsi = self._calculate_rsi(close, 14)
            if rsi is not None and rsi < 20:
                risk += 10
                warnings.append(f'RSI={rsi:.1f}，极度超卖')

            # 5. MACD死叉
            macd_signal = self._analyze_macd(close)
            if macd_signal == 'death_cross':
                risk += 15
                warnings.append('MACD死叉')
            elif macd_signal == 'below_zero':
                risk += 5
                warnings.append('MACD在零轴下方')

        except Exception as e:
            logger.warning(f"技术面风险分析失败: {e}")

        return min(100, risk), warnings

    def _analyze_valuation_risk(self, symbol: str, price_info: Dict) -> tuple:
        """分析估值风险"""
        risk = 30
        warnings = []

        try:
            pe = price_info.get('pe_ttm', 0)
            pb = price_info.get('pb', 0)

            # PE风险
            if pe and pe > 100:
                risk += 25
                warnings.append(f'PE={pe:.1f}，估值泡沫风险')
            elif pe and pe > 60:
                risk += 15
                warnings.append(f'PE={pe:.1f}，估值偏高')
            elif pe and pe < 0:
                risk += 30
                warnings.append('PE为负，公司亏损')

            # PB风险
            if pb and pb > 10:
                risk += 15
                warnings.append(f'PB={pb:.1f}，估值过高')

            # 市值风险（小市值波动大）
            total_mv = price_info.get('total_mv', 0)
            if total_mv and total_mv < 2000000000:  # 20亿以下
                risk += 10
                warnings.append('小市值股票，波动风险大')

        except Exception as e:
            logger.warning(f"估值风险分析失败: {e}")

        return min(100, risk), warnings

    def _analyze_capital_risk(self, symbol: str, price_info: Dict) -> tuple:
        """分析资金面风险"""
        risk = 30
        warnings = []

        try:
            # 换手率异常
            turnover = price_info.get('turnover_rate', 0)
            if turnover and turnover > 30:
                risk += 20
                warnings.append(f'换手率{turnover:.1f}%，资金大幅换手')
            elif turnover and turnover < 0.5:
                risk += 10
                warnings.append(f'换手率{turnover:.1f}%，流动性风险')

            # 量比异常
            volume_ratio = price_info.get('volume_ratio', 1)
            if volume_ratio and volume_ratio > 5:
                risk += 15
                warnings.append(f'量比{volume_ratio:.1f}，成交异常放大')

            # 资金流向
            flow = self.data.get_money_flow(symbol)
            if not flow.empty and '主力净流入' in flow.columns:
                net_flow = flow['主力净流入'].iloc[-1] if len(flow) > 0 else 0
                if net_flow < -10000000:  # 净流出超过1000万
                    risk += 20
                    warnings.append('主力资金大幅流出')

        except Exception as e:
            logger.warning(f"资金面风险分析失败: {e}")

        return min(100, risk), warnings

    def _analyze_fundamental_risk(self, symbol: str) -> tuple:
        """分析基本面风险"""
        risk = 30
        warnings = []

        try:
            financial = self.data.get_financial_data(symbol)
            if financial:
                # ROE风险
                roe = financial.get('roe', 0)
                if roe and roe < 0:
                    risk += 25
                    warnings.append(f'ROE={roe:.1f}%，盈利能力差')
                elif roe and roe < 5:
                    risk += 10
                    warnings.append(f'ROE={roe:.1f}%，盈利能力弱')

                # 负债率风险
                debt_ratio = financial.get('debt_ratio', 0)
                if debt_ratio and debt_ratio > 70:
                    risk += 20
                    warnings.append(f'资产负债率{debt_ratio:.1f}%，财务风险高')

        except Exception as e:
            logger.warning(f"基本面风险分析失败: {e}")

        return min(100, risk), warnings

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

    def _analyze_macd(self, close: pd.Series) -> str:
        """分析MACD"""
        if len(close) < 35:
            return 'unknown'

        exp1 = close.ewm(span=12, adjust=False).mean()
        exp2 = close.ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()

        if macd.iloc[-1] < signal.iloc[-1] and macd.iloc[-2] >= signal.iloc[-2]:
            return 'death_cross'
        elif macd.iloc[-1] < 0:
            return 'below_zero'
        else:
            return 'above_zero'

    def _get_risk_level(self, risk: float) -> str:
        """获取风险等级"""
        if risk >= 75:
            return "高风险"
        elif risk >= 55:
            return "中高风险"
        elif risk >= 40:
            return "中等风险"
        elif risk >= 25:
            return "低风险"
        else:
            return "安全"

    def _generate_suggestions(self, risk: float, warnings: List[str]) -> List[str]:
        """生成建议"""
        suggestions = []

        if risk >= 75:
            suggestions.append("建议立即减仓或清仓")
            suggestions.append("设置止损位，严格执行")
        elif risk >= 55:
            suggestions.append("建议减仓观望")
            suggestions.append("密切关注后续走势")
        elif risk >= 40:
            suggestions.append("保持警惕，控制仓位")
        else:
            suggestions.append("风险可控，可继续持有")

        return suggestions

    def scan_high_risk_stocks(self, symbols: List[str] = None, risk_threshold: float = 60) -> pd.DataFrame:
        """
        扫描高风险股票

        Args:
            symbols: 股票列表，为空则扫描全市场
            risk_threshold: 风险阈值

        Returns:
            DataFrame: 高风险股票列表
        """
        if symbols is None:
            # 获取全市场股票
            df = self.data.get_realtime_quote()
            if df.empty:
                return pd.DataFrame()
            # 筛选跌幅较大的股票优先分析
            df['pct_change'] = pd.to_numeric(df['pct_change'], errors='coerce')
            candidates = df[df['pct_change'] < -3]
            if candidates.empty:
                candidates = df.head(50)
            symbols = candidates['symbol'].tolist()[:30]

        results = []
        for symbol in symbols:
            try:
                analysis = self.analyze(symbol)
                if analysis['total_risk'] >= risk_threshold:
                    results.append({
                        'symbol': analysis['symbol'],
                        'name': analysis['name'],
                        'price': analysis['price'],
                        'total_risk': analysis['total_risk'],
                        'risk_level': analysis['risk_level'],
                        'warnings_count': len(analysis['warnings']),
                        'top_warning': analysis['warnings'][0] if analysis['warnings'] else ''
                    })
            except Exception as e:
                logger.warning(f"分析{symbol}失败: {e}")
                continue

        df = pd.DataFrame(results)
        if not df.empty:
            df = df.sort_values('total_risk', ascending=False)
        return df

    def check_portfolio_risk(self, symbols: List[str]) -> Dict[str, Any]:
        """
        检查持仓组合风险

        Args:
            symbols: 持仓股票列表

        Returns:
            Dict: 组合风险分析
        """
        results = {
            'total_stocks': len(symbols),
            'high_risk_count': 0,
            'medium_risk_count': 0,
            'low_risk_count': 0,
            'avg_risk': 0,
            'high_risk_stocks': [],
            'suggestions': []
        }

        risks = []
        for symbol in symbols:
            try:
                analysis = self.analyze(symbol)
                risks.append(analysis['total_risk'])

                if analysis['total_risk'] >= 60:
                    results['high_risk_count'] += 1
                    results['high_risk_stocks'].append({
                        'symbol': symbol,
                        'name': analysis['name'],
                        'risk': analysis['total_risk']
                    })
                elif analysis['total_risk'] >= 40:
                    results['medium_risk_count'] += 1
                else:
                    results['low_risk_count'] += 1

            except Exception as e:
                logger.warning(f"分析{symbol}失败: {e}")
                continue

        if risks:
            results['avg_risk'] = round(sum(risks) / len(risks), 2)

        # 生成组合建议
        if results['high_risk_count'] > len(symbols) * 0.3:
            results['suggestions'].append("持仓中高风险股票占比过高，建议调整")
        if results['avg_risk'] > 50:
            results['suggestions'].append("组合整体风险偏高，建议降低仓位")

        return results
