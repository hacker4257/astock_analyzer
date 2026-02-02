"""
涨停预测模块
五维评分系统：
- 涨幅得分(30分) + 量比得分(25分) + 换手率(20分) + 封单金额(15分) + 技术面(10分)
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class LimitUpPredictor:
    """涨停预测器 - 五维评分系统"""

    def __init__(self, data_interface):
        """
        初始化涨停预测器

        Args:
            data_interface: 数据接口实例
        """
        self.data = data_interface

        # 评分权重配置
        self.weights = {
            'price_change': 30,    # 涨幅得分
            'volume_ratio': 25,    # 量比得分
            'turnover_rate': 20,   # 换手率得分
            'seal_amount': 15,     # 封单金额得分
            'technical': 10        # 技术面得分
        }

        # 知名游资席位（用于加分）
        self.famous_hot_money = [
            '拉萨', '苏州', '上海', '深圳', '杭州',
            '东方财富', '华泰', '中信', '国泰君安'
        ]

    def predict(self, date: str = None, top_n: int = 20) -> pd.DataFrame:
        """
        预测明日涨停股票

        Args:
            date: 分析日期，默认今天
            top_n: 返回前N只股票

        Returns:
            DataFrame: 涨停预测结果
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        logger.info(f"开始涨停预测分析，日期: {date}")

        # 获取今日涨停板数据
        limit_up_df = self.data.get_limit_up_list(date)
        if limit_up_df.empty:
            logger.warning("未获取到涨停板数据")
            return pd.DataFrame()

        # 获取实时行情补充数据
        realtime_df = self.data.get_realtime_quote()

        results = []
        for _, row in limit_up_df.iterrows():
            try:
                symbol = row.get('symbol', '')
                if not symbol:
                    continue

                # 计算五维得分
                scores = self._calculate_scores(row, realtime_df)

                # 获取技术面得分
                tech_score = self._calculate_technical_score(symbol)
                scores['technical'] = tech_score

                # 计算总分
                total_score = sum(
                    scores.get(k, 0) * (self.weights[k] / 100)
                    for k in self.weights
                )

                results.append({
                    'symbol': symbol,
                    'name': row.get('name', ''),
                    'price': row.get('price', 0),
                    'pct_change': row.get('pct_change', 0),
                    'turnover_rate': row.get('turnover_rate', 0),
                    'seal_amount': row.get('seal_amount', 0),
                    'continuous_limit': row.get('continuous_limit', 1),
                    'industry': row.get('industry', ''),
                    'score_price_change': scores.get('price_change', 0),
                    'score_volume_ratio': scores.get('volume_ratio', 0),
                    'score_turnover_rate': scores.get('turnover_rate', 0),
                    'score_seal_amount': scores.get('seal_amount', 0),
                    'score_technical': scores.get('technical', 0),
                    'total_score': round(total_score, 2),
                    'prediction': self._get_prediction_level(total_score)
                })

            except Exception as e:
                logger.warning(f"处理股票 {row.get('symbol', '')} 时出错: {e}")
                continue

        if not results:
            return pd.DataFrame()

        # 转换为DataFrame并排序
        result_df = pd.DataFrame(results)
        result_df = result_df.sort_values('total_score', ascending=False)

        return result_df.head(top_n)

    def _calculate_scores(self, row: pd.Series, realtime_df: pd.DataFrame) -> Dict[str, float]:
        """计算各维度得分"""
        scores = {}

        # 1. 涨幅得分 (0-100)
        pct_change = float(row.get('pct_change', 0) or 0)
        if pct_change >= 20:  # 20cm
            scores['price_change'] = 100
        elif pct_change >= 10:  # 涨停
            scores['price_change'] = 80 + (pct_change - 10) * 2
        else:
            scores['price_change'] = pct_change * 8

        # 2. 量比得分 (0-100)
        # 从实时行情获取量比
        symbol = row.get('symbol', '')
        volume_ratio = 1.0
        if not realtime_df.empty and symbol:
            match = realtime_df[realtime_df['symbol'] == symbol]
            if not match.empty:
                volume_ratio = float(match.iloc[0].get('volume_ratio', 1) or 1)

        if volume_ratio >= 5:
            scores['volume_ratio'] = 100
        elif volume_ratio >= 3:
            scores['volume_ratio'] = 70 + (volume_ratio - 3) * 15
        elif volume_ratio >= 1.5:
            scores['volume_ratio'] = 40 + (volume_ratio - 1.5) * 20
        else:
            scores['volume_ratio'] = volume_ratio * 26.67

        # 3. 换手率得分 (0-100)
        turnover_rate = float(row.get('turnover_rate', 0) or 0)
        # 换手率在5%-15%之间最佳
        if 5 <= turnover_rate <= 15:
            scores['turnover_rate'] = 100
        elif turnover_rate < 5:
            scores['turnover_rate'] = turnover_rate * 20
        elif turnover_rate <= 25:
            scores['turnover_rate'] = 100 - (turnover_rate - 15) * 5
        else:
            scores['turnover_rate'] = max(0, 50 - (turnover_rate - 25) * 2)

        # 4. 封单金额得分 (0-100)
        seal_amount = float(row.get('seal_amount', 0) or 0)
        # 封单金额以亿为单位评分
        seal_billion = seal_amount / 100000000
        if seal_billion >= 10:
            scores['seal_amount'] = 100
        elif seal_billion >= 5:
            scores['seal_amount'] = 70 + (seal_billion - 5) * 6
        elif seal_billion >= 1:
            scores['seal_amount'] = 30 + (seal_billion - 1) * 10
        else:
            scores['seal_amount'] = seal_billion * 30

        return scores

    def _calculate_technical_score(self, symbol: str) -> float:
        """计算技术面得分"""
        try:
            # 获取近期K线数据
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d')

            kline = self.data.get_history_kline(symbol, start_date, end_date)
            if kline.empty or len(kline) < 20:
                return 50  # 数据不足，给中等分

            # 计算技术指标
            close = kline['close'].astype(float)

            # MA5 > MA10 > MA20 趋势向上
            ma5 = close.rolling(5).mean().iloc[-1]
            ma10 = close.rolling(10).mean().iloc[-1]
            ma20 = close.rolling(20).mean().iloc[-1]

            score = 50  # 基础分

            # 均线多头排列加分
            if ma5 > ma10 > ma20:
                score += 30
            elif ma5 > ma10:
                score += 15

            # 价格在均线上方加分
            current_price = close.iloc[-1]
            if current_price > ma5:
                score += 10
            if current_price > ma20:
                score += 10

            return min(100, score)

        except Exception as e:
            logger.warning(f"计算技术面得分失败: {e}")
            return 50

    def _get_prediction_level(self, score: float) -> str:
        """根据得分获取预测等级"""
        if score >= 80:
            return "强烈推荐"
        elif score >= 65:
            return "推荐关注"
        elif score >= 50:
            return "一般"
        elif score >= 35:
            return "谨慎"
        else:
            return "不推荐"

    def analyze_continuous_limit(self, date: str = None) -> pd.DataFrame:
        """分析连板股票"""
        limit_up_df = self.data.get_limit_up_list(date)
        if limit_up_df.empty:
            return pd.DataFrame()

        # 筛选连板股
        if 'continuous_limit' in limit_up_df.columns:
            continuous = limit_up_df[limit_up_df['continuous_limit'] >= 2]
            return continuous.sort_values('continuous_limit', ascending=False)

        return pd.DataFrame()

    def get_limit_up_stats(self, date: str = None) -> Dict[str, Any]:
        """获取涨停统计"""
        limit_up_df = self.data.get_limit_up_list(date)
        if limit_up_df.empty:
            return {}

        stats = {
            'total_count': len(limit_up_df),
            'first_seal_count': 0,  # 首板数量
            'continuous_count': 0,   # 连板数量
            'industry_distribution': {},
            'avg_turnover_rate': 0,
            'avg_seal_amount': 0
        }

        if 'continuous_limit' in limit_up_df.columns:
            stats['first_seal_count'] = len(limit_up_df[limit_up_df['continuous_limit'] == 1])
            stats['continuous_count'] = len(limit_up_df[limit_up_df['continuous_limit'] >= 2])

        if 'industry' in limit_up_df.columns:
            stats['industry_distribution'] = limit_up_df['industry'].value_counts().to_dict()

        if 'turnover_rate' in limit_up_df.columns:
            stats['avg_turnover_rate'] = round(limit_up_df['turnover_rate'].mean(), 2)

        if 'seal_amount' in limit_up_df.columns:
            stats['avg_seal_amount'] = round(limit_up_df['seal_amount'].mean() / 100000000, 2)  # 亿

        return stats
