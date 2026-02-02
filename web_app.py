#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
A股智能分析系统 - Web前端
基于Streamlit构建

启动方式:
    streamlit run web_app.py
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 页面配置
st.set_page_config(
    page_title="A股智能分析系统",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .up-color { color: #ff4444; font-weight: bold; }
    .down-color { color: #00c853; font-weight: bold; }
    .stDataFrame { font-size: 14px; }
    .sidebar .sidebar-content { background-color: #f0f2f6; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_analyzer():
    """获取分析器实例（缓存）"""
    try:
        from data_layer import DataInterface
        from business_layer import (
            LimitUpPredictor,
            HotMoneyTracker,
            StockSelector,
            BuySignalAnalyzer,
            LimitDownWarning
        )

        class WebAnalyzer:
            def __init__(self):
                self.data = DataInterface(enable_cache=True)
                self.limit_up = LimitUpPredictor(self.data)
                self.hot_money = HotMoneyTracker(self.data)
                self.selector = StockSelector(self.data)
                self.buy_signal = BuySignalAnalyzer(self.data)
                self.risk_warning = LimitDownWarning(self.data)

            def close(self):
                self.data.close()

        return WebAnalyzer()
    except ImportError as e:
        st.error(f"导入模块失败: {e}")
        st.info("请确保已安装所有依赖: pip install -r requirements.txt")
        return None


def format_pct_change(val):
    """格式化涨跌幅"""
    try:
        v = float(val)
        if v > 0:
            return f"🔴 +{v:.2f}%"
        elif v < 0:
            return f"🟢 {v:.2f}%"
        else:
            return f"⚪ {v:.2f}%"
    except (ValueError, TypeError):
        return str(val)


def format_amount(val):
    """格式化成交额（亿）"""
    try:
        v = float(val) / 100000000
        return f"{v:.2f}亿"
    except (ValueError, TypeError):
        return str(val)


def render_sidebar():
    """渲染侧边栏"""
    st.sidebar.markdown("## 📊 A股智能分析系统")
    st.sidebar.markdown("---")

    menu = st.sidebar.radio(
        "功能菜单",
        [
            "🏠 首页概览",
            "🚀 涨停预测",
            "💰 游资跟踪",
            "🔍 智能选股",
            "📈 买入信号",
            "⚠️ 跌停预警",
            "📋 实时行情"
        ],
        index=0
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚙️ 设置")

    date = st.sidebar.date_input(
        "选择日期",
        value=datetime.now(),
        max_value=datetime.now()
    )

    top_n = st.sidebar.slider("显示数量", 10, 100, 20)

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    ### 📖 使用说明
    - 涨停预测：五维评分系统
    - 游资跟踪：龙虎榜分析
    - 智能选股：多策略筛选
    - 买入信号：综合评分
    - 跌停预警：风险评估
    """)

    return menu, date.strftime('%Y-%m-%d'), top_n


def render_home(analyzer):
    """渲染首页"""
    st.markdown('<h1 class="main-header">📈 A股智能分析系统</h1>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(label="🚀 涨停预测", value="五维评分", delta="智能分析")
    with col2:
        st.metric(label="💰 游资跟踪", value="龙虎榜", delta="席位识别")
    with col3:
        st.metric(label="🔍 智能选股", value="5种策略", delta="多条件筛选")
    with col4:
        st.metric(label="⚠️ 风险预警", value="实时监控", delta="避雷神器")

    st.markdown("---")

    st.markdown("### 🎯 系统架构")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        #### 📊 数据层
        - **akshare** - 财务数据最全
        - **efinance** - 实时行情最快
        - **baostock** - 历史复权最准

        智能路由 + 自动容错
        """)

    with col2:
        st.markdown("""
        #### 🧠 业务层
        - 涨停预测 - 五维评分
        - 游资跟踪 - 席位分析
        - 智能选股 - 多策略
        - 买入信号 - 综合评分
        - 跌停预警 - 风险评估
        """)

    with col3:
        st.markdown("""
        #### 🖥️ 交互层
        - Web界面 (Streamlit)
        - 命令行界面 (Rich)
        - 数据可视化
        - 实时刷新
        """)

    st.markdown("---")

    st.markdown("### 📈 快速开始")
    st.info("👈 请在左侧菜单选择功能开始分析")


def render_limit_up(analyzer, date, top_n):
    """渲染涨停预测页面"""
    st.markdown("## 🚀 涨停预测分析")
    st.markdown(f"分析日期: **{date}**")

    st.markdown("""
    ### 📊 五维评分系统
    | 维度 | 权重 | 说明 |
    |------|------|------|
    | 涨幅得分 | 30% | 涨幅越大得分越高 |
    | 量比得分 | 25% | 量比>3分数高 |
    | 换手率 | 20% | 5%-15%最佳 |
    | 封单金额 | 15% | 封单越大越强 |
    | 技术面 | 10% | 均线多头排列 |
    """)

    if st.button("🔍 开始分析", key="limit_up_btn"):
        with st.spinner("正在分析涨停数据..."):
            try:
                result = analyzer.limit_up.predict(date, top_n)
                if result is not None and not result.empty:
                    st.success(f"✅ 找到 {len(result)} 只潜力股")

                    # 显示表格
                    display_cols = ['symbol', 'name', 'price', 'pct_change',
                                    'turnover_rate', 'total_score', 'prediction']
                    if all(col in result.columns for col in display_cols):
                        st.dataframe(
                            result[display_cols].style.background_gradient(
                                subset=['total_score'], cmap='RdYlGn'
                            ),
                            use_container_width=True
                        )
                    else:
                        st.dataframe(result, use_container_width=True)

                    # 统计信息
                    stats = analyzer.limit_up.get_limit_up_stats(date)
                    if stats:
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("涨停总数", stats.get('total_count', 0))
                        with col2:
                            st.metric("首板数量", stats.get('first_seal_count', 0))
                        with col3:
                            st.metric("连板数量", stats.get('continuous_count', 0))
                else:
                    st.warning("未获取到涨停数据，可能是非交易日或数据源暂时不可用")
            except Exception as e:
                st.error(f"分析失败: {e}")


def render_hot_money(analyzer, date, top_n):
    """渲染游资跟踪页面"""
    st.markdown("## 💰 游资跟踪分析")
    st.markdown(f"分析日期: **{date}**")

    st.markdown("""
    ### 🏦 知名游资席位
    - **拉萨系** - 激进风格，擅长打板
    - **苏州系** - 稳健风格，持股周期长
    - **上海系** - 混合风格
    - **深圳系** - 激进风格
    """)

    if st.button("🔍 开始分析", key="hot_money_btn"):
        with st.spinner("正在分析龙虎榜数据..."):
            try:
                result = analyzer.hot_money.get_dragon_tiger_analysis(date)
                if result is not None and not result.empty:
                    st.success(f"✅ 找到 {len(result)} 条龙虎榜记录")
                    st.dataframe(result, use_container_width=True)

                    # 摘要
                    summary = analyzer.hot_money.get_summary(date)
                    if summary:
                        st.markdown("### 📊 龙虎榜摘要")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("上榜股票数", summary.get('total_stocks', 0))
                        with col2:
                            st.metric("净买入股票", summary.get('net_buy_stocks', 0))
                        with col3:
                            st.metric("净卖出股票", summary.get('net_sell_stocks', 0))
                else:
                    st.warning("未获取到龙虎榜数据")
            except Exception as e:
                st.error(f"分析失败: {e}")


def render_stock_selector(analyzer, top_n):
    """渲染智能选股页面"""
    st.markdown("## 🔍 智能选股")

    strategies = analyzer.selector.get_available_strategies()

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### 📋 选股策略")
        strategy = st.radio(
            "选择策略",
            [s['name'] for s in strategies],
            format_func=lambda x: next(
                (s['description'] for s in strategies if s['name'] == x), x
            )
        )

    with col2:
        st.markdown("### ⚙️ 自定义条件")

        col_a, col_b = st.columns(2)
        with col_a:
            pe_range = st.slider("PE范围", 0, 100, (5, 50))
            pb_range = st.slider("PB范围", 0.0, 20.0, (0.5, 10.0))
        with col_b:
            cap_range = st.slider("市值范围(亿)", 10, 5000, (50, 1000))
            exclude_st = st.checkbox("排除ST股票", value=True)

    if st.button("🔍 开始选股", key="selector_btn"):
        with st.spinner("正在筛选股票..."):
            try:
                result = analyzer.selector.select_by_strategy(strategy, top_n)
                if result is not None and not result.empty:
                    st.success(f"✅ 筛选出 {len(result)} 只股票")
                    st.dataframe(result, use_container_width=True)
                else:
                    st.warning("未找到符合条件的股票")
            except Exception as e:
                st.error(f"选股失败: {e}")


def render_buy_signal(analyzer):
    """渲染买入信号页面"""
    st.markdown("## 📈 买入信号分析")

    col1, col2 = st.columns([1, 2])

    with col1:
        symbol = st.text_input("股票代码", value="600000", placeholder="输入股票代码")

        st.markdown("""
        ### 📊 评分维度
        - **技术面** (40%) - RSI、MACD、均线
        - **资金面** (30%) - 主力流向、量比
        - **估值** (20%) - PE、PB、ROE
        - **趋势** (10%) - 近期涨跌幅
        """)

    with col2:
        if st.button("🔍 分析买入信号", key="buy_signal_btn"):
            with st.spinner(f"正在分析 {symbol}..."):
                try:
                    result = analyzer.buy_signal.analyze(symbol)
                    if result:
                        # 显示基本信息
                        st.markdown(f"### {result.get('name', symbol)} ({symbol})")

                        col_a, col_b, col_c = st.columns(3)
                        with col_a:
                            st.metric("当前价格", f"¥{result.get('price', 0):.2f}")
                        with col_b:
                            score = result.get('total_score', 0)
                            st.metric("综合评分", f"{score:.1f}")
                        with col_c:
                            signal = result.get('signal', '未知')
                            st.metric("交易信号", signal)

                        # 评分详情
                        st.markdown("### 📊 评分详情")
                        scores = result.get('scores', {})
                        if scores:
                            score_df = pd.DataFrame([
                                {'维度': k, '得分': v}
                                for k, v in scores.items()
                            ])
                            st.bar_chart(score_df.set_index('维度'))

                        # 分析原因
                        reasons = result.get('reasons', [])
                        if reasons:
                            st.markdown("### ✅ 分析原因")
                            for r in reasons[:5]:
                                st.success(r)

                        # 风险提示
                        risks = result.get('risks', [])
                        if risks:
                            st.markdown("### ⚠️ 风险提示")
                            for r in risks:
                                st.warning(r)
                    else:
                        st.warning("未获取到分析结果")
                except Exception as e:
                    st.error(f"分析失败: {e}")


def render_risk_warning(analyzer):
    """渲染跌停预警页面"""
    st.markdown("## ⚠️ 跌停预警分析")

    tab1, tab2 = st.tabs(["单只股票分析", "批量风险扫描"])

    with tab1:
        symbol = st.text_input("股票代码", value="600000", key="risk_symbol")

        if st.button("🔍 分析风险", key="risk_btn"):
            with st.spinner(f"正在分析 {symbol} 的风险..."):
                try:
                    result = analyzer.risk_warning.analyze(symbol)
                    if result:
                        st.markdown(f"### {result.get('name', symbol)} ({symbol})")

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("当前价格", f"¥{result.get('price', 0):.2f}")
                        with col2:
                            risk = result.get('total_risk', 0)
                            st.metric("风险评分", f"{risk:.1f}")
                        with col3:
                            level = result.get('risk_level', '未知')
                            st.metric("风险等级", level)

                        # 风险详情
                        risk_scores = result.get('risk_scores', {})
                        if risk_scores:
                            st.markdown("### 📊 风险详情")
                            risk_df = pd.DataFrame([
                                {'维度': k, '风险值': v}
                                for k, v in risk_scores.items()
                            ])
                            st.bar_chart(risk_df.set_index('维度'))

                        # 警告
                        warnings = result.get('warnings', [])
                        if warnings:
                            st.markdown("### ⚠️ 风险警告")
                            for w in warnings:
                                st.error(w)

                        # 建议
                        suggestions = result.get('suggestions', [])
                        if suggestions:
                            st.markdown("### 💡 操作建议")
                            for s in suggestions:
                                st.info(s)
                except Exception as e:
                    st.error(f"分析失败: {e}")

    with tab2:
        risk_threshold = st.slider("风险阈值", 30, 90, 60)

        if st.button("🔍 扫描高风险股票", key="scan_risk_btn"):
            with st.spinner("正在扫描高风险股票..."):
                try:
                    result = analyzer.risk_warning.scan_high_risk_stocks(
                        risk_threshold=risk_threshold
                    )
                    if result is not None and not result.empty:
                        st.warning(f"⚠️ 发现 {len(result)} 只高风险股票")
                        st.dataframe(result, use_container_width=True)
                    else:
                        st.success("未发现高风险股票")
                except Exception as e:
                    st.error(f"扫描失败: {e}")


def render_realtime_quote(analyzer):
    """渲染实时行情页面"""
    st.markdown("## 📋 实时行情")

    symbols_input = st.text_input(
        "股票代码（多个用逗号分隔）",
        value="600000,000001,300750",
        placeholder="输入股票代码"
    )

    if st.button("🔍 获取行情", key="quote_btn"):
        symbols = [s.strip() for s in symbols_input.split(',') if s.strip()]

        with st.spinner("正在获取实时行情..."):
            try:
                result = analyzer.data.get_realtime_quote(symbols)
                if result is not None and not result.empty:
                    st.success(f"✅ 获取到 {len(result)} 只股票行情")

                    # 格式化显示
                    display_cols = ['symbol', 'name', 'price', 'pct_change',
                                    'volume', 'amount', 'turnover_rate', 'pe_ttm', 'pb']
                    available_cols = [c for c in display_cols if c in result.columns]

                    st.dataframe(result[available_cols], use_container_width=True)
                else:
                    st.warning("未获取到行情数据")
            except Exception as e:
                st.error(f"获取行情失败: {e}")


def main():
    """主函数"""
    # 获取分析器
    analyzer = get_analyzer()

    if analyzer is None:
        st.error("系统初始化失败，请检查依赖是否安装完整")
        st.code("pip install -r requirements.txt")
        return

    # 渲染侧边栏
    menu, date, top_n = render_sidebar()

    # 根据菜单渲染页面
    if "首页" in menu:
        render_home(analyzer)
    elif "涨停预测" in menu:
        render_limit_up(analyzer, date, top_n)
    elif "游资跟踪" in menu:
        render_hot_money(analyzer, date, top_n)
    elif "智能选股" in menu:
        render_stock_selector(analyzer, top_n)
    elif "买入信号" in menu:
        render_buy_signal(analyzer)
    elif "跌停预警" in menu:
        render_risk_warning(analyzer)
    elif "实时行情" in menu:
        render_realtime_quote(analyzer)

    # 页脚
    st.markdown("---")
    st.markdown(
        "<center>A股智能分析系统 v1.0 | 数据来源: akshare, efinance, baostock</center>",
        unsafe_allow_html=True
    )


if __name__ == '__main__':
    main()
