#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
A股智能分析系统 - 快速测试脚本
验证系统是否可以正常运行
"""

import sys
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.dirname(current_dir))


def check_dependencies():
    """检查依赖是否安装"""
    print("=" * 50)
    print("检查依赖安装情况")
    print("=" * 50)

    dependencies = {
        'pandas': '数据处理',
        'numpy': '数值计算',
        'rich': '命令行美化',
        'streamlit': 'Web界面',
        'akshare': '数据源-akshare',
        'efinance': '数据源-efinance',
        'baostock': '数据源-baostock',
        'yfinance': '数据源-雅虎财经'
    }

    missing = []
    for pkg, desc in dependencies.items():
        try:
            __import__(pkg)
            print(f"  ✓ {pkg:12} - {desc}")
        except ImportError:
            print(f"  ✗ {pkg:12} - {desc} [未安装]")
            missing.append(pkg)

    print()
    if missing:
        print(f"缺少 {len(missing)} 个依赖，请运行:")
        print("  pip install -r requirements.txt")
        return False
    else:
        print("所有依赖已安装 ✓")
        return True


def test_data_sources():
    """测试数据源连接"""
    print("\n" + "=" * 50)
    print("测试数据源连接")
    print("=" * 50)

    # 测试 akshare
    print("\n>>> 测试 akshare...")
    try:
        import akshare as ak
        df = ak.stock_zh_a_spot_em()
        if not df.empty:
            print(f"  ✓ akshare 连接成功，获取到 {len(df)} 只股票")
        else:
            print("  ✗ akshare 返回空数据")
    except Exception as e:
        print(f"  ✗ akshare 连接失败: {e}")

    # 测试 yfinance
    print("\n>>> 测试 yfinance (雅虎财经)...")
    try:
        import yfinance as yf
        ticker = yf.Ticker("600000.SS")
        hist = ticker.history(period="5d")
        if not hist.empty:
            print(f"  ✓ yfinance 连接成功，获取到 {len(hist)} 条K线数据")
        else:
            print("  ✗ yfinance 返回空数据")
    except Exception as e:
        print(f"  ✗ yfinance 连接失败: {e}")

    # 测试 baostock
    print("\n>>> 测试 baostock...")
    try:
        import baostock as bs
        lg = bs.login()
        if lg.error_code == '0':
            print("  ✓ baostock 登录成功")
            bs.logout()
        else:
            print(f"  ✗ baostock 登录失败: {lg.error_msg}")
    except Exception as e:
        print(f"  ✗ baostock 连接失败: {e}")


def test_analyzer():
    """测试分析系统"""
    print("\n" + "=" * 50)
    print("测试分析系统")
    print("=" * 50)

    try:
        # 直接导入各层模块
        from data_layer import DataInterface
        from business_layer import LimitUpPredictor

        print("\n>>> 初始化数据接口...")
        data = DataInterface(enable_cache=True)
        print("  ✓ 数据接口初始化成功")

        print("\n>>> 测试获取实时行情...")
        quote = data.get_realtime_quote(['600000'])
        if quote is not None and not quote.empty:
            row = quote.iloc[0]
            name = row.get('name', '浦发银行')
            price = row.get('price', 0)
            print(f"  ✓ 获取行情成功: {name} 价格: {price}")
        else:
            print("  ✗ 获取行情失败")

        print("\n>>> 测试获取历史K线...")
        from datetime import datetime, timedelta
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        kline = data.get_history_kline('600000', start_date, end_date)
        if kline is not None and not kline.empty:
            print(f"  ✓ 获取K线成功: {len(kline)} 条数据")
        else:
            print("  ✗ 获取K线失败")

        data.close()
        print("\n  ✓ 分析系统测试完成")

    except Exception as e:
        print(f"  ✗ 分析系统测试失败: {e}")
        import traceback
        traceback.print_exc()


def main():
    print()
    print("╔════════════════════════════════════════════════╗")
    print("║       A股智能分析系统 - 快速测试               ║")
    print("╚════════════════════════════════════════════════╝")
    print()

    # 检查依赖
    if not check_dependencies():
        print("\n请先安装依赖后再运行测试")
        return

    # 测试数据源
    test_data_sources()

    # 测试分析系统
    test_analyzer()

    print("\n" + "=" * 50)
    print("测试完成！")
    print("=" * 50)
    print("\n启动方式:")
    print("  Web界面:    streamlit run web_app.py")
    print("  命令行:     python main.py")
    print("  Windows:    双击 start.bat")
    print()


if __name__ == '__main__':
    main()
