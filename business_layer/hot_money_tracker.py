"""
游资跟踪模块
龙虎榜数据深度挖掘：
- 自动识别知名游资席位
- 统计每个席位的净买入、胜率
- 找出"聪明钱"的流向
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class HotMoneyTracker:
    """游资跟踪器"""

    def __init__(self, data_interface):
        """
        初始化游资跟踪器

        Args:
            data_interface: 数据接口实例
        """
        self.data = data_interface

        # 知名游资席位关键词
        self.famous_seats = {
            # 拉萨系
            '拉萨': {'type': '游资', 'style': '激进', 'region': '西藏'},
            '拉萨东环路': {'type': '游资', 'style': '激进', 'region': '西藏'},
            '拉萨团结路': {'type': '游资', 'style': '激进', 'region': '西藏'},

            # 苏州系
            '苏州': {'type': '游资', 'style': '稳健', 'region': '江苏'},

            # 上海系
            '上海': {'type': '游资', 'style': '混合', 'region': '上海'},

            # 深圳系
            '深圳': {'type': '游资', 'style': '激进', 'region': '广东'},

            # 杭州系
            '杭州': {'type': '游资', 'style': '稳健', 'region': '浙江'},

            # 知名营业部
            '东方财富': {'type': '散户', 'style': '跟风', 'region': '全国'},
            '华泰': {'type': '机构', 'style': '稳健', 'region': '全国'},
            '中信': {'type': '机构', 'style': '稳健', 'region': '全国'},
            '国泰君安': {'type': '机构', 'style': '稳健', 'region': '全国'},
            '招商': {'type': '机构', 'style': '稳健', 'region': '全国'},
            '广发': {'type': '机构', 'style': '稳健', 'region': '全国'},
            '海通': {'type': '机构', 'style': '稳健', 'region': '全国'},

            # 著名游资
            '银河绍兴': {'type': '游资', 'style': '激进', 'region': '浙江'},
            '华鑫上海': {'type': '游资', 'style': '激进', 'region': '上海'},
        }

    def get_dragon_tiger_analysis(self, date: str = None) -> pd.DataFrame:
        """
        获取龙虎榜分析

        Args:
            date: 日期

        Returns:
            DataFrame: 龙虎榜分析结果
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        logger.info(f"分析龙虎榜数据，日期: {date}")

        df = self.data.get_dragon_tiger_list(date)
        if df.empty:
            logger.warning("未获取到龙虎榜数据")
            return pd.DataFrame()

        # 添加分析字段
        results = []
        for _, row in df.iterrows():
            analysis = {
                'symbol': row.get('symbol', ''),
                'name': row.get('name', ''),
                'date': row.get('date', date),
                'close': row.get('close', 0),
                'pct_change': row.get('pct_change', 0),
                'net_buy': row.get('net_buy', 0),
                'buy_amount': row.get('buy_amount', 0),
                'sell_amount': row.get('sell_amount', 0),
                'reason': row.get('reason', ''),
                'signal': self._analyze_signal(row)
            }
            results.append(analysis)

        return pd.DataFrame(results)

    def _analyze_signal(self, row: pd.Series) -> str:
        """分析买卖信号"""
        net_buy = float(row.get('net_buy', 0) or 0)
        pct_change = float(row.get('pct_change', 0) or 0)

        if net_buy > 0 and pct_change > 5:
            return "强势买入"
        elif net_buy > 0:
            return "买入"
        elif net_buy < 0 and pct_change < -5:
            return "强势卖出"
        elif net_buy < 0:
            return "卖出"
        else:
            return "中性"

    def identify_hot_money(self, seat_name: str) -> Dict[str, Any]:
        """
        识别游资席位

        Args:
            seat_name: 席位名称

        Returns:
            Dict: 席位信息
        """
        for keyword, info in self.famous_seats.items():
            if keyword in seat_name:
                return {
                    'name': seat_name,
                    'keyword': keyword,
                    'is_famous': True,
                    **info
                }

        return {
            'name': seat_name,
            'keyword': '',
            'is_famous': False,
            'type': '未知',
            'style': '未知',
            'region': '未知'
        }

    def track_seat_activity(self, seat_keyword: str, days: int = 30) -> pd.DataFrame:
        """
        跟踪特定席位的活动

        Args:
            seat_keyword: 席位关键词
            days: 回溯天数

        Returns:
            DataFrame: 席位活动记录
        """
        activities = []
        end_date = datetime.now()

        for i in range(days):
            date = (end_date - timedelta(days=i)).strftime('%Y-%m-%d')
            try:
                df = self.data.get_dragon_tiger_list(date)
                if df.empty:
                    continue

                # 这里需要获取详细的席位数据
                # 由于API限制，简化处理
                activities.append({
                    'date': date,
                    'seat': seat_keyword,
                    'count': len(df)  # 简化：当日龙虎榜数量
                })

            except Exception as e:
                logger.warning(f"获取{date}数据失败: {e}")
                continue

        return pd.DataFrame(activities)

    def get_hot_money_ranking(self, date: str = None, top_n: int = 20) -> pd.DataFrame:
        """
        获取游资净买入排名

        Args:
            date: 日期
            top_n: 返回前N名

        Returns:
            DataFrame: 游资排名
        """
        df = self.data.get_dragon_tiger_list(date)
        if df.empty:
            return pd.DataFrame()

        # 按净买入排序
        if 'net_buy' in df.columns:
            df = df.sort_values('net_buy', ascending=False)
            return df.head(top_n)

        return df.head(top_n)

    def analyze_stock_hot_money(self, symbol: str) -> Dict[str, Any]:
        """
        分析个股的游资动向

        Args:
            symbol: 股票代码

        Returns:
            Dict: 游资分析结果
        """
        detail = self.data.get_hot_money_detail(symbol)
        if detail.empty:
            return {
                'symbol': symbol,
                'has_hot_money': False,
                'famous_seats': [],
                'total_net_buy': 0
            }

        # 识别知名游资
        famous_seats = []
        total_net_buy = 0

        for _, row in detail.iterrows():
            seat_name = str(row.get('营业部名称', ''))
            seat_info = self.identify_hot_money(seat_name)

            if seat_info['is_famous']:
                famous_seats.append({
                    'name': seat_name,
                    'type': seat_info['type'],
                    'style': seat_info['style'],
                    'buy_amount': row.get('买入金额', 0),
                    'sell_amount': row.get('卖出金额', 0)
                })

            buy = float(row.get('买入金额', 0) or 0)
            sell = float(row.get('卖出金额', 0) or 0)
            total_net_buy += (buy - sell)

        return {
            'symbol': symbol,
            'has_hot_money': len(famous_seats) > 0,
            'famous_seats': famous_seats,
            'famous_count': len(famous_seats),
            'total_net_buy': total_net_buy,
            'signal': '游资关注' if len(famous_seats) >= 2 else ('有游资' if famous_seats else '无游资')
        }

    def get_hot_money_focus_stocks(self, date: str = None) -> pd.DataFrame:
        """
        获取游资重点关注的股票

        Args:
            date: 日期

        Returns:
            DataFrame: 游资关注股票列表
        """
        df = self.get_dragon_tiger_analysis(date)
        if df.empty:
            return pd.DataFrame()

        # 筛选净买入为正且涨幅较大的
        focus_stocks = df[
            (df['net_buy'] > 0) &
            (df['pct_change'] > 3)
        ].copy()

        if focus_stocks.empty:
            return df.head(10)

        # 按净买入排序
        focus_stocks = focus_stocks.sort_values('net_buy', ascending=False)

        return focus_stocks

    def calculate_seat_win_rate(self, seat_keyword: str, days: int = 60) -> Dict[str, Any]:
        """
        计算席位胜率（买入后N日涨幅为正的比例）

        Args:
            seat_keyword: 席位关键词
            days: 统计天数

        Returns:
            Dict: 胜率统计
        """
        # 由于需要大量历史数据，这里返回模拟数据
        # 实际使用时需要积累历史数据
        return {
            'seat': seat_keyword,
            'total_trades': 0,
            'win_count': 0,
            'win_rate': 0,
            'avg_return': 0,
            'note': '需要积累历史数据'
        }

    def get_summary(self, date: str = None) -> Dict[str, Any]:
        """
        获取龙虎榜摘要

        Args:
            date: 日期

        Returns:
            Dict: 摘要信息
        """
        df = self.data.get_dragon_tiger_list(date)
        if df.empty:
            return {}

        summary = {
            'date': date or datetime.now().strftime('%Y-%m-%d'),
            'total_stocks': len(df),
            'net_buy_stocks': 0,
            'net_sell_stocks': 0,
            'total_net_buy': 0,
            'top_buy_stock': None,
            'top_sell_stock': None
        }

        if 'net_buy' in df.columns:
            df['net_buy'] = pd.to_numeric(df['net_buy'], errors='coerce')
            summary['net_buy_stocks'] = len(df[df['net_buy'] > 0])
            summary['net_sell_stocks'] = len(df[df['net_buy'] < 0])
            summary['total_net_buy'] = df['net_buy'].sum()

            if not df.empty:
                top_buy = df.loc[df['net_buy'].idxmax()]
                top_sell = df.loc[df['net_buy'].idxmin()]
                summary['top_buy_stock'] = {
                    'symbol': top_buy.get('symbol', ''),
                    'name': top_buy.get('name', ''),
                    'net_buy': top_buy.get('net_buy', 0)
                }
                summary['top_sell_stock'] = {
                    'symbol': top_sell.get('symbol', ''),
                    'name': top_sell.get('name', ''),
                    'net_buy': top_sell.get('net_buy', 0)
                }

        return summary
