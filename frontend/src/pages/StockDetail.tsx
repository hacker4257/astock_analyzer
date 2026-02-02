import { useParams } from 'react-router-dom'
import { Card, Row, Col, Statistic, Descriptions, Spin, Tag, Tabs } from 'antd'
import { useQuery } from '@tanstack/react-query'
import dayjs from 'dayjs'
import { getRealtimeQuote, getKlineData, analyzeBuySignal, analyzeRisk } from '../services/api'
import KlineChart from '../components/KlineChart'
import ScoreCard from '../components/ScoreCard'

export default function StockDetail() {
  const { symbol } = useParams<{ symbol: string }>()

  const { data: quotes, isLoading: loadingQuote } = useQuery({
    queryKey: ['quote', symbol],
    queryFn: () => getRealtimeQuote(symbol ? [symbol] : []),
    enabled: !!symbol,
  })

  const { data: klineData, isLoading: loadingKline } = useQuery({
    queryKey: ['kline', symbol],
    queryFn: () => getKlineData(
      symbol!,
      dayjs().subtract(6, 'month').format('YYYY-MM-DD'),
      dayjs().format('YYYY-MM-DD')
    ),
    enabled: !!symbol,
  })

  const { data: buySignal } = useQuery({
    queryKey: ['buySignal', symbol],
    queryFn: () => analyzeBuySignal(symbol!),
    enabled: !!symbol,
  })

  const { data: riskAnalysis } = useQuery({
    queryKey: ['risk', symbol],
    queryFn: () => analyzeRisk(symbol!),
    enabled: !!symbol,
  })

  const stock = quotes?.[0]

  if (loadingQuote) {
    return (
      <div className="text-center py-16">
        <Spin size="large" />
      </div>
    )
  }

  if (!stock) {
    return (
      <Card>
        <div className="text-center text-gray-400 py-8">
          未找到股票信息: {symbol}
        </div>
      </Card>
    )
  }

  const pctChangeColor = stock.pct_change > 0 ? 'text-up' : stock.pct_change < 0 ? 'text-down' : ''

  const tabItems = [
    {
      key: 'kline',
      label: 'K线图',
      children: (
        <Spin spinning={loadingKline}>
          <KlineChart data={klineData || []} height={500} />
        </Spin>
      ),
    },
    {
      key: 'buy',
      label: '买入信号',
      children: buySignal ? (
        <div>
          <Row gutter={16} className="mb-4">
            <Col span={6}>
              <ScoreCard title="技术面" score={buySignal.scores?.technical || 0} />
            </Col>
            <Col span={6}>
              <ScoreCard title="资金面" score={buySignal.scores?.capital || 0} />
            </Col>
            <Col span={6}>
              <ScoreCard title="估值" score={buySignal.scores?.valuation || 0} />
            </Col>
            <Col span={6}>
              <ScoreCard title="趋势" score={buySignal.scores?.trend || 0} />
            </Col>
          </Row>
          <Card size="small" title="分析原因">
            {buySignal.reasons?.map((r, i) => (
              <Tag key={i} color="green" className="mb-1 mr-1">{r}</Tag>
            ))}
          </Card>
        </div>
      ) : <Spin />,
    },
    {
      key: 'risk',
      label: '风险预警',
      children: riskAnalysis ? (
        <div>
          <Row gutter={16} className="mb-4">
            <Col span={6}>
              <ScoreCard title="技术面风险" score={riskAnalysis.risk_scores?.technical || 0} type="risk" />
            </Col>
            <Col span={6}>
              <ScoreCard title="估值风险" score={riskAnalysis.risk_scores?.valuation || 0} type="risk" />
            </Col>
            <Col span={6}>
              <ScoreCard title="资金面风险" score={riskAnalysis.risk_scores?.capital || 0} type="risk" />
            </Col>
            <Col span={6}>
              <ScoreCard title="基本面风险" score={riskAnalysis.risk_scores?.fundamental || 0} type="risk" />
            </Col>
          </Row>
          <Card size="small" title="风险警告">
            {riskAnalysis.warnings?.map((w, i) => (
              <Tag key={i} color="red" className="mb-1 mr-1">{w}</Tag>
            ))}
          </Card>
        </div>
      ) : <Spin />,
    },
  ]

  return (
    <div>
      {/* 股票基本信息 */}
      <Card className="mb-4">
        <Row gutter={24} align="middle">
          <Col span={6}>
            <div className="text-2xl font-bold">{stock.name}</div>
            <div className="text-gray-500">{stock.symbol}</div>
          </Col>
          <Col span={6}>
            <Statistic
              title="现价"
              value={stock.price}
              precision={2}
              prefix="¥"
              valueStyle={{ fontSize: 32 }}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title="涨跌幅"
              value={stock.pct_change}
              precision={2}
              suffix="%"
              prefix={stock.pct_change > 0 ? '+' : ''}
              valueStyle={{
                color: stock.pct_change > 0 ? '#ef4444' : stock.pct_change < 0 ? '#22c55e' : undefined,
                fontSize: 32,
              }}
            />
          </Col>
          <Col span={6}>
            {buySignal && (
              <div className="text-center">
                <div className="text-sm text-gray-500 mb-1">综合评分</div>
                <div className="text-3xl font-bold">{buySignal.total_score?.toFixed(1)}</div>
                <Tag color={buySignal.signal?.includes('买入') ? 'success' : 'warning'}>
                  {buySignal.signal}
                </Tag>
              </div>
            )}
          </Col>
        </Row>
      </Card>

      {/* 详细数据 */}
      <Card className="mb-4">
        <Descriptions column={6} size="small">
          <Descriptions.Item label="今开">{stock.open?.toFixed(2)}</Descriptions.Item>
          <Descriptions.Item label="最高">
            <span className="text-up">{stock.high?.toFixed(2)}</span>
          </Descriptions.Item>
          <Descriptions.Item label="最低">
            <span className="text-down">{stock.low?.toFixed(2)}</span>
          </Descriptions.Item>
          <Descriptions.Item label="昨收">{stock.pre_close?.toFixed(2)}</Descriptions.Item>
          <Descriptions.Item label="成交量">{((stock.volume || 0) / 10000).toFixed(0)}万</Descriptions.Item>
          <Descriptions.Item label="成交额">{((stock.amount || 0) / 100000000).toFixed(2)}亿</Descriptions.Item>
          <Descriptions.Item label="换手率">{stock.turnover_rate?.toFixed(2)}%</Descriptions.Item>
          <Descriptions.Item label="量比">{stock.volume_ratio?.toFixed(2)}</Descriptions.Item>
          <Descriptions.Item label="PE(TTM)">{stock.pe_ttm?.toFixed(2)}</Descriptions.Item>
          <Descriptions.Item label="PB">{stock.pb?.toFixed(2)}</Descriptions.Item>
          <Descriptions.Item label="总市值">{((stock.total_mv || 0) / 100000000).toFixed(0)}亿</Descriptions.Item>
          <Descriptions.Item label="流通市值">{((stock.circ_mv || 0) / 100000000).toFixed(0)}亿</Descriptions.Item>
        </Descriptions>
      </Card>

      {/* K线和分析 */}
      <Card>
        <Tabs items={tabItems} />
      </Card>
    </div>
  )
}
