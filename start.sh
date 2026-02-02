#!/bin/bash
echo "========================================"
echo "  A股智能分析系统 - 快速启动"
echo "========================================"
echo

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到Python，请先安装Python 3.8+"
    exit 1
fi

# 检查并安装依赖
echo "[1/3] 检查依赖..."
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "[1/3] 安装依赖中..."
    pip3 install -r requirements.txt
fi

echo
echo "[2/3] 选择启动方式:"
echo "  1. Web界面 (推荐)"
echo "  2. 命令行界面"
echo
read -p "请输入选择 (1/2): " choice

if [ "$choice" = "1" ]; then
    echo
    echo "[3/3] 启动Web界面..."
    echo "浏览器访问: http://localhost:8501"
    echo
    streamlit run web_app.py
else
    echo
    echo "[3/3] 启动命令行界面..."
    python3 main.py
fi
