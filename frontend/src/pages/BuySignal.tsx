import { useState } from 'react'
import { Card, Input, Button, Row, Col, Tag, List, Progress, Spin, Alert } from 'antd'
import { useQuery } from '@tanstack/react-query'
import { analyzeBuySignal } from '../services/api'
import ScoreCard from '../components/ScoreCard'

export default function BuySignal() {
  const [symbol, setSymbol] = useState<string>('600000')

  const { data: analysis, isLoading, refetch } = useQuery({
    queryKey: ['buySignal', symbol],
    queryFn: () => analyzeBuySignal(symbol),
    enabled: false,
  })

  const getSignalColor = (signal: string) => {
    if (signal?.includes('买入') || signal?.includes('推荐')) return 'success'
    if (signal?.includes('观望')) return 'warning'
    return 'error'
  }

  return (
    <div>
      <Card title="买入信号分析" className="mb-4">
        <div className="flex items-center gap-4 mb-4">
          <Input
            placeholder="输入股票代码"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            style={{ width: 200 }}
            onPressEnter={() => refetch()}
          />
          <Button type="primary" onClick={() => refetch()} loading={isLoading}>
            分析
          </Button>
        </div>

        <div className="bg-blue-50 p-4 rounded-lg">
          <h4 className="font-semibold mb-2">评分维度说明</h4>
          <Row gutter={16}>
            <Col span={6}>
              <div className="text-center">
                <div className="text-lg font-bold text-blue-500">40%</div>
                <div className="text-xs text-gray-500">技术面 (RSI、MACD、均线)</div>
              </div>
            </Col>
            <Col span={6}>
              <div className="text-center">
                <div className="text-lg font-bold text-green-500">30%</div>
                <div className="text-xs text-gray-500">资金面 (主力流向、量比)</div>
              </div>
            </Col>
            <Col span={6}>
              <div className="text-center">
                <div className="text-lg font-bold text-orange-500">20%</div>
                <div className="text-xs text-gray-500">估值 (PE、PB、ROE)</div>
              </div>
            </Col>
            <Col span={6}>
              <div className="text-center">
                <div className="text-lg font-bold text-purple-500">10%</div>
                <div className="text-xs text-gray-500">趋势 (近期涨跌幅)</div>
              </div>
            </Col>
          </Row>
        </div>
      </Card>

      {/* 分析结果 */}
      {analysis && (
        <>
          {/* 基本信息 */}
          <Card className="mb-4">
            <Row gutter={16} align="middle">
              <Col span={8}>
                <div className="text-2xl font-bold">{analysis.name}</div>
                <div className="text-gray-500">{analysis.symbol}</div>
              </Col>
              <Col span={8}>
                <div className="text-3xl font-bold">¥{analysis.price?.toFixed(2)}</div>
              </Col>
              <Col span={8}>
                <div className="text-center">
                  <div className="text-4xl font-bold mb-2">{analysis.total_score?.toFixed(1)}</div>
                  <Tag color={getSignalColor(analysis.signal)} style={{ fontSize: 16, padding: '4px 16px' }}>
                    {analysis.signal}
                  </Tag>
                </div>
              </Col>
            </Row>
          </Card>

          {/* 评分详情 */}
          <Row gutter={16} className="mb-4">
            <Col span={6}>
              <ScoreCard title="技术面" score={analysis.scores?.technical || 0} />
            </Col>
            <Col span={6}>
              <ScoreCard title="资金面" score={analysis.scores?.capital || 0} />
            </Col>
            <Col span={6}>
              <ScoreCard title="估值" score={analysis.scores?.valuation || 0} />
            </Col>
            <Col span={6}>
              <ScoreCard title="趋势" score={analysis.scores?.trend || 0} />
            </Col>
          </Row>

          {/* 分析原因和风险 */}
          <Row gutter={16}>
            <Col span={12}>
              <Card title="分析原因" size="small">
                <List
                  size="small"
                  dataSource={analysis.reasons || []}
                  renderItem={(item) => (
                    <List.Item>
                      <Tag color="green">✓</Tag> {item}
                    </List.Item>
                  )}
                />
              </Card>
            </Col>
            <Col span={12}>
              <Card title="风险提示" size="small">
                {analysis.risks?.length ? (
                  <List
                    size="small"
                    dataSource={analysis.risks}
                    renderItem={(item) => (
                      <List.Item>
                        <Tag color="red">!</Tag> {item}
                      </List.Item>
                    )}
                  />
                ) : (
                  <Alert message="暂无明显风险" type="success" showIcon />
                )}
              </Card>
            </Col>
          </Row>
        </>
      )}

      {!analysis && !isLoading && (
        <Card>
          <div className="text-center text-gray-400 py-8">
            输入股票代码，点击分析按钮开始
          </div>
        </Card>
      )}

      {isLoading && (
        <Card>
          <div className="text-center py-8">
            <Spin size="large" />
            <div className="mt-4 text-gray-500">正在分析中...</div>
          </div>
        </Card>
      )}
    </div>
  )
}
