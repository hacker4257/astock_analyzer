#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
A股智能分析系统 - 使用示例

运行前请先安装依赖:
    pip install -r requirements.txt
"""

import sys
sys.path.insert(0, '..')

from astock_analyzer import AStockAnalyzer, DataInterface
from astock_analyzer.business_layer import (
    LimitUpPredictor,
    HotMoneyTracker,
    StockSelector,
    BuySignalAnalyzer,
    LimitDownWarning
)


def demo_basic_usage():
    """基础用法示例"""
    print("=" * 60)
    print("A股智能分析系统 - 基础用法示例")
    print("=" * 60)

    # 初始化系统
    analyzer = AStockAnalyzer()

    # 1. 涨停预测
    print("\n>>> 1. 涨停预测")
    # result = analyzer.predict_limit_up(top_n=10)

    # 2. 游资跟踪
    print("\n>>> 2. 游资跟踪")
    # result = analyzer.track_hot_money()

    # 3. 智能选股
    print("\n>>> 3. 智能选股 - 价值投资策略")
    # result = analyzer.smart_select(strategy='value', top_n=10)

    # 4. 买入信号分析
    print("\n>>> 4. 买入信号分析 - 600000")
    # result = analyzer.analyze_buy_signal('600000')

    # 5. 风险预警
    print("\n>>> 5. 风险预警分析 - 600000")
    # result = analyzer.check_risk('600000')

    analyzer.close()
    print("\n示例完成！")


def demo_data_layer():
    """数据层使用示例"""
    print("=" * 60)
    print("数据层使用示例")
    print("=" * 60)

    # 初始化数据接口
    data = DataInterface()

    # 获取实时行情
    print("\n>>> 获取实时行情")
    # quote = data.get_realtime_quote(['600000', '000001'])
    # print(quote)

    # 获取历史K线
    print("\n>>> 获取历史K线")
    # kline = data.get_history_kline('600000', '2024-01-01', '2024-01-31')
    # print(kline)

    # 获取涨停板数据
    print("\n>>> 获取涨停板数据")
    # limit_up = data.get_limit_up_list()
    # print(limit_up)

    # 获取龙虎榜数据
    print("\n>>> 获取龙虎榜数据")
    # dragon = data.get_dragon_tiger_list()
    # print(dragon)

    data.close()


def demo_business_layer():
    """业务层使用示例"""
    print("=" * 60)
    print("业务层使用示例")
    print("=" * 60)

    data = DataInterface()

    # 涨停预测器
    print("\n>>> 涨停预测器")
    predictor = LimitUpPredictor(data)
    # result = predictor.predict(top_n=10)
    # stats = predictor.get_limit_up_stats()

    # 游资跟踪器
    print("\n>>> 游资跟踪器")
    tracker = HotMoneyTracker(data)
    # analysis = tracker.get_dragon_tiger_analysis()
    # summary = tracker.get_summary()

    # 智能选股器
    print("\n>>> 智能选股器")
    selector = StockSelector(data)
    # 自定义条件选股
    # result = selector.select({
    #     'pe_min': 5,
    #     'pe_max': 20,
    #     'pb_max': 3,
    #     'market_cap_min': 100
    # })
    # 策略选股
    # result = selector.select_by_strategy('value')

    # 买入信号分析器
    print("\n>>> 买入信号分析器")
    signal_analyzer = BuySignalAnalyzer(data)
    # result = signal_analyzer.analyze('600000')
    # opportunities = signal_analyzer.find_buy_opportunities()

    # 跌停预警器
    print("\n>>> 跌停预警器")
    warning = LimitDownWarning(data)
    # result = warning.analyze('600000')
    # high_risk = warning.scan_high_risk_stocks()

    data.close()


def demo_strategies():
    """选股策略示例"""
    print("=" * 60)
    print("选股策略示例")
    print("=" * 60)

    data = DataInterface()
    selector = StockSelector(data)

    strategies = selector.get_available_strategies()
    print("\n可用策略:")
    for s in strategies:
        print(f"  - {s['name']}: {s['description']}")

    # 价值投资
    print("\n>>> 价值投资策略")
    # result = selector.select_by_strategy('value', top_n=10)

    # 成长股
    print("\n>>> 成长股策略")
    # result = selector.select_by_strategy('growth', top_n=10)

    # 动量策略
    print("\n>>> 动量策略")
    # result = selector.select_by_strategy('momentum', top_n=10)

    data.close()


if __name__ == '__main__':
    print("A股智能分析系统 - 示例程序")
    print("注意: 实际运行需要安装依赖并取消注释相关代码")
    print()

    demo_basic_usage()
    # demo_data_layer()
    # demo_business_layer()
    # demo_strategies()
