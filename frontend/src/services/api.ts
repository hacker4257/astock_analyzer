import axios from 'axios'
import type {
  Stock,
  KlineData,
  LimitUpPrediction,
  DragonTiger,
  BuySignalAnalysis,
  RiskAnalysis,
  Strategy,
} from '../types'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// 实时行情
export const getRealtimeQuote = async (symbols?: string[]): Promise<Stock[]> => {
  const params = symbols ? { symbols: symbols.join(',') } : {}
  const res = await api.get('/quote/realtime', { params })
  return res.data || []
}

// 历史K线
export const getKlineData = async (
  symbol: string,
  startDate?: string,
  endDate?: string,
  frequency: string = 'daily'
): Promise<KlineData[]> => {
  const res = await api.get('/quote/kline', {
    params: { symbol, start_date: startDate, end_date: endDate, frequency },
  })
  return res.data || []
}

// 涨停预测
export const getLimitUpPrediction = async (
  date?: string,
  topN: number = 20
): Promise<LimitUpPrediction[]> => {
  const res = await api.get('/analysis/limit-up', {
    params: { date, top_n: topN },
  })
  return res.data || []
}

// 涨停统计
export const getLimitUpStats = async (date?: string) => {
  const res = await api.get('/analysis/limit-up/stats', { params: { date } })
  return res.data || {}
}

// 龙虎榜
export const getDragonTiger = async (date?: string): Promise<DragonTiger[]> => {
  const res = await api.get('/analysis/dragon-tiger', { params: { date } })
  return res.data || []
}

// 龙虎榜摘要
export const getDragonTigerSummary = async (date?: string) => {
  const res = await api.get('/analysis/dragon-tiger/summary', { params: { date } })
  return res.data || {}
}

// 智能选股
export const selectStocks = async (
  strategy?: string,
  filters?: Record<string, number>,
  topN: number = 30
): Promise<Stock[]> => {
  const res = await api.post('/analysis/select', {
    strategy,
    filters,
    top_n: topN,
  })
  return res.data || []
}

// 获取选股策略列表
export const getStrategies = async (): Promise<Strategy[]> => {
  const res = await api.get('/analysis/strategies')
  return res.data || []
}

// 买入信号分析
export const analyzeBuySignal = async (symbol: string): Promise<BuySignalAnalysis> => {
  const res = await api.get('/analysis/buy-signal', { params: { symbol } })
  return res.data
}

// 风险预警分析
export const analyzeRisk = async (symbol: string): Promise<RiskAnalysis> => {
  const res = await api.get('/analysis/risk', { params: { symbol } })
  return res.data
}

// 扫描高风险股票
export const scanHighRisk = async (threshold: number = 60): Promise<RiskAnalysis[]> => {
  const res = await api.get('/analysis/risk/scan', { params: { threshold } })
  return res.data || []
}

// 搜索股票
export const searchStock = async (keyword: string): Promise<Stock[]> => {
  const res = await api.get('/stock/search', { params: { keyword } })
  return res.data || []
}

export default api
