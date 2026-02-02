#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
A股智能分析系统 - FastAPI后端
提供RESTful API接口

启动方式:
    uvicorn api_server:app --reload --port 8000
"""

import sys
import os
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 添加项目路径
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

# 创建FastAPI应用
app = FastAPI(
    title="A股智能分析系统 API",
    description="提供涨停预测、游资跟踪、智能选股、买入信号、风险预警等功能",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化数据接口和业务模块
data_interface = DataInterface(enable_cache=True)
limit_up_predictor = LimitUpPredictor(data_interface)
hot_money_tracker = HotMoneyTracker(data_interface)
stock_selector = StockSelector(data_interface)
buy_signal_analyzer = BuySignalAnalyzer(data_interface)
risk_warning = LimitDownWarning(data_interface)


# ==================== 请求/响应模型 ====================

class SelectRequest(BaseModel):
    strategy: Optional[str] = None
    filters: Optional[Dict[str, float]] = None
    top_n: int = 30


class ApiResponse(BaseModel):
    success: bool
    data: Any
    message: Optional[str] = None


# ==================== 行情接口 ====================

@app.get("/api/quote/realtime")
async def get_realtime_quote(symbols: Optional[str] = None):
    """获取实时行情"""
    try:
        symbol_list = symbols.split(',') if symbols else None
        df = data_interface.get_realtime_quote(symbol_list)
        if df.empty:
            return {"success": True, "data": []}
        return {"success": True, "data": df.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/quote/kline")
async def get_kline(
    symbol: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    frequency: str = "daily"
):
    """获取历史K线"""
    try:
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if not start_date:
            start_date = (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d')

        df = data_interface.get_history_kline(symbol, start_date, end_date, frequency)
        if df.empty:
            return {"success": True, "data": []}
        return {"success": True, "data": df.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 涨停预测接口 ====================

@app.get("/api/analysis/limit-up")
async def get_limit_up_prediction(
    date: Optional[str] = None,
    top_n: int = Query(default=20, ge=1, le=100)
):
    """涨停预测"""
    try:
        df = limit_up_predictor.predict(date, top_n)
        if df.empty:
            return {"success": True, "data": []}
        return {"success": True, "data": df.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/limit-up/stats")
async def get_limit_up_stats(date: Optional[str] = None):
    """涨停统计"""
    try:
        stats = limit_up_predictor.get_limit_up_stats(date)
        return {"success": True, "data": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 龙虎榜接口 ====================

@app.get("/api/analysis/dragon-tiger")
async def get_dragon_tiger(date: Optional[str] = None):
    """龙虎榜分析"""
    try:
        df = hot_money_tracker.get_dragon_tiger_analysis(date)
        if df.empty:
            return {"success": True, "data": []}
        return {"success": True, "data": df.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/dragon-tiger/summary")
async def get_dragon_tiger_summary(date: Optional[str] = None):
    """龙虎榜摘要"""
    try:
        summary = hot_money_tracker.get_summary(date)
        return {"success": True, "data": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 智能选股接口 ====================

@app.post("/api/analysis/select")
async def select_stocks(request: SelectRequest):
    """智能选股"""
    try:
        if request.strategy:
            df = stock_selector.select_by_strategy(request.strategy, request.top_n)
        else:
            df = stock_selector.select(request.filters, request.top_n)

        if df.empty:
            return {"success": True, "data": []}
        return {"success": True, "data": df.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/strategies")
async def get_strategies():
    """获取选股策略列表"""
    try:
        strategies = stock_selector.get_available_strategies()
        return {"success": True, "data": strategies}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 买入信号接口 ====================

@app.get("/api/analysis/buy-signal")
async def analyze_buy_signal(symbol: str):
    """买入信号分析"""
    try:
        result = buy_signal_analyzer.analyze(symbol)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 风险预警接口 ====================

@app.get("/api/analysis/risk")
async def analyze_risk(symbol: str):
    """风险预警分析"""
    try:
        result = risk_warning.analyze(symbol)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/risk/scan")
async def scan_high_risk(threshold: float = Query(default=60, ge=0, le=100)):
    """扫描高风险股票"""
    try:
        df = risk_warning.scan_high_risk_stocks(risk_threshold=threshold)
        if df.empty:
            return {"success": True, "data": []}
        return {"success": True, "data": df.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 股票搜索接口 ====================

@app.get("/api/stock/search")
async def search_stock(keyword: str):
    """搜索股票"""
    try:
        df = data_interface.get_stock_list()
        if df.empty:
            return {"success": True, "data": []}

        # 按代码或名称搜索
        mask = df['symbol'].str.contains(keyword, na=False) | \
               df['name'].str.contains(keyword, na=False)
        result = df[mask].head(20)

        return {"success": True, "data": result.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 健康检查 ====================

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


# ==================== 启动事件 ====================

@app.on_event("shutdown")
async def shutdown_event():
    """关闭时清理资源"""
    data_interface.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
