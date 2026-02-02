"""
买入信号模块
综合评分系统：
- 技术指标(RSI、MACD)
- 资金面分析
- 综合评分
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class BuySignalAnalyzer:
    """买入信号分析器"""

    def __init__(self, data_interface):
        """
        初始化买入信号分析器

        Args:
            data_interface: 数据接口实例
        """
        self.data = data_interface

        # 评分权重
        self.weights = {
            'technical': 40,   # 技术面
            'capital': 30,     # 资金面
            'valuation': 20,   # 估值
            'trend': 10        # 趋势
        }

    def analyze(self, symbol: str) -> Dict[str, Any]:
        """
        分析买入信号

        Args:
            symbol: 股票代码

        Returns:
            Dict: 买入信号分析结果
        """
        logger.info(f"分析买入信号: {symbol}")

        result = {
            'symbol': symbol,
            'name': '',
            'price': 0,
            'scores': {},
            'total_score': 0,
            'signal': '',
            'reasons': [],
            'risks': []
        }

        # 获取实时行情
        price_info = self.data.get_stock_price(symbol)
        if not price_info:
            logger.warning(f"无法获取{symbol}的行情数据")
            return result

        result['name'] = price_info.get('name', '')
        result['price'] = price_info.get('price', 0)

        # 计算各维度得分
        tech_score, tech_reasons = self._analyze_technical(symbol)
        capital_score, capital_reasons = self._analyze_capital(symbol)
        valuation_score, valuation_reasons = self._analyze_valuation(symbol, price_info)
        trend_score, trend_reasons = self._analyze_trend(symbol)

        result['scores'] = {
            'technical': tech_score,
            'capital': capital_score,
            'valuation': valuation_score,
            'trend': trend_score
        }

        # 计算总分
        total_score = (
            tech_score * self.weights['technical'] / 100 +
            capital_score * self.weights['capital'] / 100 +
            valuation_score * self.weights['valuation'] / 100 +
            trend_score * self.weights['trend'] / 100
        )
        result['total_score'] = round(total_score, 2)

        # 汇总原因
        result['reasons'] = tech_reasons + capital_reasons + valuation_reasons + trend_reasons

        # 生成信号
        result['signal'] = self._generate_signal(total_score)

        # 风险提示
        result['risks'] = self._identify_risks(symbol, price_info)

        return result

    def _analyze_technical(self, symbol: str) -> tuple:
        """分析技术面"""
        score = 50
        reasons = []

        try:
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=120)).strftime('%Y-%m-%d')

            kline = self.data.get_history_kline(symbol, start_date, end_date)
            if kline.empty or len(kline) < 30:
                return score, ['数据不足，无法分析技术面']

            close = kline['close'].astype(float)
            high = kline['high'].astype(float)
            low = kline['low'].astype(float)

            # 1. RSI分析
            rsi = self._calculate_rsi(close, 14)
            if rsi is not None:
                if rsi < 30:
                    score += 20
                    reasons.append(f'RSI={rsi:.1f}，超卖区域，可能反弹')
                elif rsi < 50:
                    score += 10
                    reasons.append(f'RSI={rsi:.1f}，偏弱但有反弹空间')
                elif rsi > 70:
                    score -= 10
                    reasons.append(f'RSI={rsi:.1f}，超买区域，注意风险')

            # 2. MACD分析
            macd_signal = self._analyze_macd(close)
            if macd_signal == 'golden_cross':
                score += 15
                reasons.append('MACD金叉，买入信号')
            elif macd_signal == 'above_zero':
                score += 10
                reasons.append('MACD在零轴上方，多头趋势')
            elif macd_signal == 'death_cross':
                score -= 15
                reasons.append('MACD死叉，卖出信号')

            # 3. 均线分析
            ma5 = close.rolling(5).mean().iloc[-1]
            ma10 = close.rolling(10).mean().iloc[-1]
            ma20 = close.rolling(20).mean().iloc[-1]
            current = close.iloc[-1]

            if ma5 > ma10 > ma20:
                score += 15
                reasons.append('均线多头排列')
            elif current > ma20:
                score += 5
                reasons.append('股价在20日均线上方')
            elif current < ma20:
                score -= 5
                reasons.append('股价在20日均线下方')

            # 4. 支撑位分析
            support = low.rolling(20).min().iloc[-1]
            resistance = high.rolling(20).max().iloc[-1]
            if current <= support * 1.05:
                score += 10
                reasons.append(f'接近支撑位{support:.2f}')

        except Exception as e:
            logger.warning(f"技术面分析失败: {e}")

        return min(100, max(0, score)), reasons

    def _analyze_capital(self, symbol: str) -> tuple:
        """分析资金面"""
        score = 50
        reasons = []

        try:
            # 获取资金流向
            flow = self.data.get_money_flow(symbol)
            if not flow.empty:
                # 简化处理：检查最近的资金流向
                if '主力净流入' in flow.columns:
                    net_flow = flow['主力净流入'].iloc[-1] if len(flow) > 0 else 0
                    if net_flow > 0:
                        score += 20
                        reasons.append('主力资金净流入')
                    else:
                        score -= 10
                        reasons.append('主力资金净流出')

            # 获取实时行情中的量比
            quote = self.data.get_stock_price(symbol)
            if quote:
                volume_ratio = quote.get('volume_ratio', 1)
                if volume_ratio and volume_ratio > 2:
                    score += 15
                    reasons.append(f'量比{volume_ratio:.1f}，成交活跃')
                elif volume_ratio and volume_ratio < 0.5:
                    score -= 10
                    reasons.append(f'量比{volume_ratio:.1f}，成交低迷')

        except Exception as e:
            logger.warning(f"资金面分析失败: {e}")

        return min(100, max(0, score)), reasons

    def _analyze_valuation(self, symbol: str, price_info: Dict) -> tuple:
        """分析估值"""
        score = 50
        reasons = []

        try:
            # 从实时行情获取PE、PB
            pe = price_info.get('pe_ttm', 0)
            pb = price_info.get('pb', 0)

            if pe and pe > 0:
                if pe < 15:
                    score += 20
                    reasons.append(f'PE={pe:.1f}，估值较低')
                elif pe < 30:
                    score += 10
                    reasons.append(f'PE={pe:.1f}，估值合理')
                elif pe > 60:
                    score -= 15
                    reasons.append(f'PE={pe:.1f}，估值偏高')

            if pb and pb > 0:
                if pb < 1.5:
                    score += 15
                    reasons.append(f'PB={pb:.1f}，破净或接近净资产')
                elif pb < 3:
                    score += 5
                    reasons.append(f'PB={pb:.1f}，估值合理')
                elif pb > 8:
                    score -= 10
                    reasons.append(f'PB={pb:.1f}，估值偏高')

            # 获取财务数据
            financial = self.data.get_financial_data(symbol)
            if financial:
                roe = financial.get('roe', 0)
                if roe and roe > 15:
                    score += 10
                    reasons.append(f'ROE={roe:.1f}%，盈利能力强')

        except Exception as e:
            logger.warning(f"估值分析失败: {e}")

        return min(100, max(0, score)), reasons

    def _analyze_trend(self, symbol: str) -> tuple:
        """分析趋势"""
        score = 50
        reasons = []

        try:
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d')

            kline = self.data.get_history_kline(symbol, start_date, end_date)
            if kline.empty or len(kline) < 20:
                return score, ['数据不足']

            close = kline['close'].astype(float)

            # 计算近期涨跌幅
            pct_5d = (close.iloc[-1] / close.iloc[-5] - 1) * 100 if len(close) >= 5 else 0
            pct_20d = (close.iloc[-1] / close.iloc[-20] - 1) * 100 if len(close) >= 20 else 0

            if pct_5d > 0 and pct_20d > 0:
                score += 15
                reasons.append(f'近5日涨{pct_5d:.1f}%，近20日涨{pct_20d:.1f}%，上升趋势')
            elif pct_5d > 0:
                score += 5
                reasons.append(f'近5日涨{pct_5d:.1f}%，短期反弹')
            elif pct_20d < -20:
                score += 10
                reasons.append(f'近20日跌{pct_20d:.1f}%，可能超跌反弹')

        except Exception as e:
            logger.warning(f"趋势分析失败: {e}")

        return min(100, max(0, score)), reasons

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

        # 计算MACD
        exp1 = close.ewm(span=12, adjust=False).mean()
        exp2 = close.ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()

        # 判断信号
        if macd.iloc[-1] > signal.iloc[-1] and macd.iloc[-2] <= signal.iloc[-2]:
            return 'golden_cross'
        elif macd.iloc[-1] < signal.iloc[-1] and macd.iloc[-2] >= signal.iloc[-2]:
            return 'death_cross'
        elif macd.iloc[-1] > 0:
            return 'above_zero'
        else:
            return 'below_zero'

    def _generate_signal(self, score: float) -> str:
        """生成买入信号"""
        if score >= 75:
            return "强烈买入"
        elif score >= 60:
            return "建议买入"
        elif score >= 45:
            return "观望"
        elif score >= 30:
            return "谨慎"
        else:
            return "不建议买入"

    def _identify_risks(self, symbol: str, price_info: Dict) -> List[str]:
        """识别风险"""
        risks = []

        # 检查涨幅过大
        pct_change = price_info.get('pct_change', 0)
        if pct_change and pct_change > 7:
            risks.append(f'今日涨幅{pct_change:.1f}%，追高风险')

        # 检查换手率过高
        turnover = price_info.get('turnover_rate', 0)
        if turnover and turnover > 20:
            risks.append(f'换手率{turnover:.1f}%，波动风险大')

        # 检查PE过高
        pe = price_info.get('pe_ttm', 0)
        if pe and pe > 100:
            risks.append(f'PE={pe:.1f}，估值风险')

        return risks

    def batch_analyze(self, symbols: List[str]) -> pd.DataFrame:
        """
        批量分析买入信号

        Args:
            symbols: 股票代码列表

        Returns:
            DataFrame: 分析结果
        """
        results = []
        for symbol in symbols:
            try:
                analysis = self.analyze(symbol)
                results.append({
                    'symbol': analysis['symbol'],
                    'name': analysis['name'],
                    'price': analysis['price'],
                    'total_score': analysis['total_score'],
                    'signal': analysis['signal'],
                    'tech_score': analysis['scores'].get('technical', 0),
                    'capital_score': analysis['scores'].get('capital', 0),
                    'valuation_score': analysis['scores'].get('valuation', 0)
                })
            except Exception as e:
                logger.warning(f"分析{symbol}失败: {e}")
                continue

        df = pd.DataFrame(results)
        if not df.empty:
            df = df.sort_values('total_score', ascending=False)
        return df

    def find_buy_opportunities(self, top_n: int = 20) -> pd.DataFrame:
        """
        寻找买入机会

        Args:
            top_n: 返回数量

        Returns:
            DataFrame: 买入机会列表
        """
        # 获取涨幅适中的股票
        df = self.data.get_realtime_quote()
        if df.empty:
            return pd.DataFrame()

        # 筛选涨幅1%-5%的股票
        df['pct_change'] = pd.to_numeric(df['pct_change'], errors='coerce')
        candidates = df[(df['pct_change'] >= 1) & (df['pct_change'] <= 5)]

        if candidates.empty:
            candidates = df.head(50)

        # 批量分析
        symbols = candidates['symbol'].tolist()[:30]  # 限制数量
        return self.batch_analyze(symbols).head(top_n)
