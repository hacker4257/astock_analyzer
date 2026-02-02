#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
A股智能分析系统 - 主程序入口
提供命令行交互界面

使用方法:
    python main.py              # 启动交互式菜单
    python main.py --help       # 查看帮助
"""

import sys
import os
import argparse
from datetime import datetime

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from data_layer import DataInterface
from business_layer import (
    LimitUpPredictor,
    HotMoneyTracker,
    StockSelector,
    BuySignalAnalyzer,
    LimitDownWarning
)
from ui_layer import RichUI


class AStockAnalyzer:
    """A股智能分析系统主类"""

    def __init__(self, enable_cache: bool = True):
        # 初始化数据层
        self.data = DataInterface(enable_cache=enable_cache)

        # 初始化业务层
        self.limit_up = LimitUpPredictor(self.data)
        self.hot_money = HotMoneyTracker(self.data)
        self.selector = StockSelector(self.data)
        self.buy_signal = BuySignalAnalyzer(self.data)
        self.risk_warning = LimitDownWarning(self.data)

        # 初始化交互层
        self.ui = RichUI()

    def predict_limit_up(self, date: str = None, top_n: int = 20):
        """涨停预测"""
        self.ui.print_title("涨停预测分析")
        result = self.limit_up.predict(date, top_n)
        self.ui.print_stock_table(result, "涨停预测排行")
        return result

    def track_hot_money(self, date: str = None):
        """游资跟踪"""
        self.ui.print_title("游资跟踪分析")
        analysis = self.hot_money.get_dragon_tiger_analysis(date)
        self.ui.print_stock_table(analysis, "龙虎榜分析")
        summary = self.hot_money.get_summary(date)
        self.ui.print_summary(summary, "龙虎榜摘要")
        return analysis

    def smart_select(self, strategy: str = None, filters: dict = None, top_n: int = 30):
        """智能选股"""
        self.ui.print_title("智能选股")
        if strategy:
            result = self.selector.select_by_strategy(strategy, top_n)
        else:
            result = self.selector.select(filters, top_n)
        self.ui.print_stock_table(result, f"选股结果 - {strategy or '自定义条件'}")
        return result

    def analyze_buy_signal(self, symbol: str):
        """买入信号分析"""
        self.ui.print_title(f"买入信号分析 - {symbol}")
        result = self.buy_signal.analyze(symbol)
        self.ui.print_analysis_result(result, "买入信号分析")
        return result

    def check_risk(self, symbol: str):
        """风险检查"""
        self.ui.print_title(f"风险预警分析 - {symbol}")
        result = self.risk_warning.analyze(symbol)
        self.ui.print_analysis_result(result, "风险预警分析")
        return result

    def scan_risks(self, risk_threshold: float = 60):
        """扫描高风险股票"""
        self.ui.print_title("高风险股票扫描")
        result = self.risk_warning.scan_high_risk_stocks(risk_threshold=risk_threshold)
        self.ui.print_stock_table(result, "高风险股票列表")
        return result

    def get_realtime_quote(self, symbols: list = None):
        """获取实时行情"""
        result = self.data.get_realtime_quote(symbols)
        if symbols:
            self.ui.print_stock_table(result, "实时行情")
        return result

    def close(self):
        """关闭系统"""
        self.data.close()
        self.ui.print_success("系统已关闭")


def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description='A股智能分析系统 - 涨停预测 | 游资跟踪 | 智能选股 | 买入信号 | 风险预警',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python main.py                          # 启动交互式菜单
  python main.py --limit-up               # 涨停预测
  python main.py --hot-money              # 游资跟踪
  python main.py --select value           # 价值投资选股
  python main.py --analyze 600000         # 分析买入信号
  python main.py --risk 600000            # 风险预警分析
  python main.py --scan-risk              # 扫描高风险股票
        '''
    )

    parser.add_argument('--limit-up', action='store_true', help='涨停预测分析')
    parser.add_argument('--hot-money', action='store_true', help='游资跟踪分析')
    parser.add_argument('--select', type=str, metavar='STRATEGY',
                        help='智能选股 (value/growth/momentum/low_pe/small_cap)')
    parser.add_argument('--analyze', type=str, metavar='SYMBOL', help='买入信号分析')
    parser.add_argument('--risk', type=str, metavar='SYMBOL', help='风险预警分析')
    parser.add_argument('--scan-risk', action='store_true', help='扫描高风险股票')
    parser.add_argument('--quote', type=str, metavar='SYMBOLS', help='获取实时行情，多个代码用逗号分隔')
    parser.add_argument('--date', type=str, help='指定日期 (YYYY-MM-DD)')
    parser.add_argument('--top', type=int, default=20, help='返回数量 (默认20)')
    parser.add_argument('--no-cache', action='store_true', help='禁用缓存')

    return parser


def interactive_menu(analyzer: AStockAnalyzer):
    """交互式菜单"""
    ui = analyzer.ui

    menu_options = [
        {'name': '涨停预测', 'description': '五维评分预测明日涨停股'},
        {'name': '游资跟踪', 'description': '龙虎榜数据深度分析'},
        {'name': '智能选股', 'description': '多条件筛选优质股票'},
        {'name': '买入信号', 'description': '综合评分分析买入时机'},
        {'name': '跌停预警', 'description': '风险评估避免踩雷'},
        {'name': '实时行情', 'description': '获取股票实时行情'},
        {'name': '退出', 'description': '退出系统'}
    ]

    while True:
        ui.print_title("A股智能分析系统 v1.0")
        ui.print_menu(menu_options, "功能菜单")

        choice = ui.get_input("\n请选择功能 (1-7)", "1")

        try:
            choice = int(choice)
        except ValueError:
            ui.print_error("请输入有效的数字")
            continue

        if choice == 1:
            # 涨停预测
            date = ui.get_input("请输入日期 (留空为今天)", "")
            date = date if date else None
            analyzer.predict_limit_up(date)

        elif choice == 2:
            # 游资跟踪
            date = ui.get_input("请输入日期 (留空为今天)", "")
            date = date if date else None
            analyzer.track_hot_money(date)

        elif choice == 3:
            # 智能选股
            ui.print_subtitle("可用策略")
            strategies = analyzer.selector.get_available_strategies()
            for i, s in enumerate(strategies, 1):
                ui.print(f"  {i}. {s['name']} - {s['description']}")

            strategy_choice = ui.get_input("\n请选择策略 (1-5)", "1")
            try:
                idx = int(strategy_choice) - 1
                if 0 <= idx < len(strategies):
                    strategy = strategies[idx]['name']
                    analyzer.smart_select(strategy=strategy)
                else:
                    ui.print_error("无效的策略选择")
            except ValueError:
                ui.print_error("请输入有效的数字")

        elif choice == 4:
            # 买入信号
            symbol = ui.get_input("请输入股票代码", "600000")
            analyzer.analyze_buy_signal(symbol)

        elif choice == 5:
            # 跌停预警
            sub_choice = ui.get_input("1.单只股票分析 2.扫描高风险股票", "1")
            if sub_choice == "1":
                symbol = ui.get_input("请输入股票代码", "600000")
                analyzer.check_risk(symbol)
            else:
                analyzer.scan_risks()

        elif choice == 6:
            # 实时行情
            symbols = ui.get_input("请输入股票代码 (多个用逗号分隔)", "600000,000001")
            symbol_list = [s.strip() for s in symbols.split(',')]
            analyzer.get_realtime_quote(symbol_list)

        elif choice == 7:
            # 退出
            if ui.confirm("确定要退出吗?"):
                analyzer.close()
                ui.print_success("感谢使用，再见！")
                break

        else:
            ui.print_error("无效的选择，请重新输入")

        # 等待用户按键继续
        ui.get_input("\n按回车键继续...")


def main():
    """主函数"""
    parser = create_parser()
    args = parser.parse_args()

    # 初始化分析系统
    enable_cache = not args.no_cache
    analyzer = AStockAnalyzer(enable_cache=enable_cache)

    try:
        # 根据参数执行相应功能
        if args.limit_up:
            analyzer.predict_limit_up(args.date, args.top)

        elif args.hot_money:
            analyzer.track_hot_money(args.date)

        elif args.select:
            analyzer.smart_select(strategy=args.select, top_n=args.top)

        elif args.analyze:
            analyzer.analyze_buy_signal(args.analyze)

        elif args.risk:
            analyzer.check_risk(args.risk)

        elif args.scan_risk:
            analyzer.scan_risks()

        elif args.quote:
            symbols = [s.strip() for s in args.quote.split(',')]
            analyzer.get_realtime_quote(symbols)

        else:
            # 无参数时启动交互式菜单
            interactive_menu(analyzer)

    except KeyboardInterrupt:
        analyzer.ui.print_warning("\n用户中断")
    except Exception as e:
        analyzer.ui.print_error(f"发生错误: {e}")
        raise
    finally:
        analyzer.close()


if __name__ == '__main__':
    main()
