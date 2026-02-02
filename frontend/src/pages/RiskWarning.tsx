import { useState } from 'react'
import { Card, Input, Button, Row, Col, Tag, List, Tabs, Slider, Table, Spin, Alert } from 'antd'
import { useQuery } from '@tanstack/react-query'
import { analyzeRisk, scanHighRisk } from '../services/api'
import ScoreCard from '../components/ScoreCard'

export default function RiskWarning() {
  const [symbol, setSymbol] = useState<string>('600000')
  const [threshold, setThreshold] = useState<number>(60)

  const { data: analysis, isLoading: loadingAnalysis, refetch: refetchAnalysis } = useQuery({
    queryKey: ['risk', symbol],
    queryFn: () => analyzeRisk(symbol),
    enabled: false,
  })

  const { data: highRiskStocks, isLoading: loadingScan, refetch: refetchScan } = useQuery({
    queryKey: ['highRisk', threshold],
    queryFn: () => scanHighRisk(threshold),
    enabled: false,
  })

  const getRiskColor = (level: string) => {
    if (level?.includes('高')) return 'error'
    if (level?.includes('中')) return 'warning'
    return 'success'
  }

  const scanColumns = [
    { title: '代码', dataIndex: 'symbol', key: 'symbol', width: 80 },
    { title: '名称', dataIndex: 'name', key: 'name', width: 100 },
    { title: '现价', dataIndex: 'price', key: 'price', width: 80, render: (v: number) => v?.toFixed(2) },
    {
      title: '风险值',
      dataIndex: 'total_risk',
      key: 'total_risk',
      width: 80,
      sorter: (a: any, b: any) => a.total_risk - b.total_risk,
      defaultSortOrder: 'descend' as const,
      render: (v: number) => {
        let color = 'success'
        if (v >= 60) color = 'error'
        else if (v >= 40) color = 'warning'
        return <Tag color={color}>{v?.toFixed(1)}</Tag>
      },
    },
    {
      title: '风险等级',
      dataIndex: 'risk_level',
      key: 'risk_level',
      width: 90,
      render: (v: string) => <Tag color={getRiskColor(v)}>{v}</Tag>,
    },
    {
      title: '主要警告',
      dataIndex: 'top_warning',
      key: 'top_warning',
      ellipsis: true,
    },
  ]

  const tabItems = [
    {
      key: 'single',
      label: '单只股票分析',
      children: (
        <div>
          <div className="flex items-center gap-4 mb-4">
            <Input
              placeholder="输入股票代码"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              style={{ width: 200 }}
              onPressEnter={() => refetchAnalysis()}
            />
            <Button type="primary" onClick={() => refetchAnalysis()} loading={loadingAnalysis}>
              分析风险
            </Button>
          </div>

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
                      <div className="text-4xl font-bold mb-2" style={{
                        color: analysis.total_risk >= 60 ? '#ef4444' : analysis.total_risk >= 40 ? '#f59e0b' : '#22c55e'
                      }}>
                        {analysis.total_risk?.toFixed(1)}
                      </div>
                      <Tag color={getRiskColor(analysis.risk_level)} style={{ fontSize: 16, padding: '4px 16px' }}>
                        {analysis.risk_level}
                      </Tag>
                    </div>
                  </Col>
                </Row>
              </Card>

              {/* 风险详情 */}
              <Row gutter={16} className="mb-4">
                <Col span={6}>
                  <ScoreCard title="技术面风险" score={analysis.risk_scores?.technical || 0} type="risk" />
                </Col>
                <Col span={6}>
                  <ScoreCard title="估值风险" score={analysis.risk_scores?.valuation || 0} type="risk" />
                </Col>
                <Col span={6}>
                  <ScoreCard title="资金面风险" score={analysis.risk_scores?.capital || 0} type="risk" />
                </Col>
                <Col span={6}>
                  <ScoreCard title="基本面风险" score={analysis.risk_scores?.fundamental || 0} type="risk" />
                </Col>
              </Row>

              {/* 警告和建议 */}
              <Row gutter={16}>
                <Col span={12}>
                  <Card title="风险警告" size="small">
                    {analysis.warnings?.length ? (
                      <List
                        size="small"
                        dataSource={analysis.warnings}
                        renderItem={(item) => (
                          <List.Item>
                            <Tag color="red">!</Tag> {item}
                          </List.Item>
                        )}
                      />
                    ) : (
                      <Alert message="暂无风险警告" type="success" showIcon />
                    )}
                  </Card>
                </Col>
                <Col span={12}>
                  <Card title="操作建议" size="small">
                    <List
                      size="small"
                      dataSource={analysis.suggestions || []}
                      renderItem={(item) => (
                        <List.Item>
                          <Tag color="blue">→</Tag> {item}
                        </List.Item>
                      )}
                    />
                  </Card>
                </Col>
              </Row>
            </>
          )}

          {!analysis && !loadingAnalysis && (
            <div className="text-center text-gray-400 py-8">
              输入股票代码，点击分析按钮开始
            </div>
          )}

          {loadingAnalysis && (
            <div className="text-center py-8">
              <Spin size="large" />
              <div className="mt-4 text-gray-500">正在分析中...</div>
            </div>
          )}
        </div>
      ),
    },
    {
      key: 'scan',
      label: '批量风险扫描',
      children: (
        <div>
          <div className="flex items-center gap-4 mb-4">
            <span>风险阈值:</span>
            <Slider
              value={threshold}
              onChange={setThreshold}
              min={30}
              max={90}
              style={{ width: 200 }}
            />
            <span>{threshold}</span>
            <Button type="primary" onClick={() => refetchScan()} loading={loadingScan}>
              开始扫描
            </Button>
          </div>

          <Alert
            message={`将扫描风险值 ≥ ${threshold} 的股票`}
            type="info"
            showIcon
            className="mb-4"
          />

          <Spin spinning={loadingScan}>
            <Table
              columns={scanColumns}
              dataSource={highRiskStocks || []}
              rowKey="symbol"
              pagination={{ pageSize: 20 }}
              size="small"
            />
          </Spin>
        </div>
      ),
    },
  ]

  return (
    <div>
      <Card title="跌停预警分析">
        <Tabs items={tabItems} />
      </Card>
    </div>
  )
}
