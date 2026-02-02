// 股票基础信息
export interface Stock {
  symbol: string
  name: string
  price: number
  pct_change: number
  change: number
  volume: number
  amount: number
  high: number
  low: number
  open: number
  pre_close: number
  turnover_rate?: number
  volume_ratio?: number
  pe_ttm?: number
  pb?: number
  total_mv?: number
  circ_mv?: number
}

// K线数据
export interface KlineData {
  date: string
  open: number
  close: number
  high: number
  low: number
  volume: number
  amount?: number
  pct_change?: number
}

// 涨停预测结果
export interface LimitUpPrediction {
  symbol: string
  name: string
  price: number
  pct_change: number
  turnover_rate: number
  seal_amount: number
  continuous_limit: number
  industry: string
  score_price_change: number
  score_volume_ratio: number
  score_turnover_rate: number
  score_seal_amount: number
  score_technical: number
  total_score: number
  prediction: string
}

// 龙虎榜数据
export interface DragonTiger {
  symbol: string
  name: string
  date: string
  close: number
  pct_change: number
  net_buy: number
  buy_amount: number
  sell_amount: number
  reason: string
  signal: string
}

// 买入信号分析
export interface BuySignalAnalysis {
  symbol: string
  name: string
  price: number
  scores: {
    technical: number
    capital: number
    valuation: number
    trend: number
  }
  total_score: number
  signal: string
  reasons: string[]
  risks: string[]
}

// 风险预警分析
export interface RiskAnalysis {
  symbol: string
  name: string
  price: number
  risk_scores: {
    technical: number
    valuation: number
    capital: number
    fundamental: number
  }
  total_risk: number
  risk_level: string
  warnings: string[]
  suggestions: string[]
}

// 选股策略
export interface Strategy {
  name: string
  description: string
}

// API响应
export interface ApiResponse<T> {
  success: boolean
  data: T
  message?: string
}
