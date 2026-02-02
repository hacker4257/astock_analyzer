import { useState } from 'react'
import { Card, Radio, Button, Slider, InputNumber, Row, Col, Spin, Divider } from 'antd'
import { useQuery } from '@tanstack/react-query'
import { selectStocks, getStrategies } from '../services/api'
import StockTable from '../components/StockTable'

const defaultFilters = {
  pe_min: 0,
  pe_max: 50,
  pb_min: 0,
  pb_max: 10,
  market_cap_min: 10,
  market_cap_max: 5000,
}

export default function StockSelect() {
  const [strategy, setStrategy] = useState<string>('value')
  const [filters, setFilters] = useState(defaultFilters)
  const [useCustom, setUseCustom] = useState(false)

  const { data: strategies } = useQuery({
    queryKey: ['strategies'],
    queryFn: getStrategies,
  })

  const { data: stocks, isLoading, refetch } = useQuery({
    queryKey: ['selectStocks', strategy, filters, useCustom],
    queryFn: () => selectStocks(useCustom ? undefined : strategy, useCustom ? filters : undefined, 50),
    enabled: false,
  })

  const strategyOptions = strategies || [
    { name: 'value', description: '价值投资 - 低PE、低PB、高ROE' },
    { name: 'growth', description: '成长股 - 中等PE、中小市值' },
    { name: 'momentum', description: '动量策略 - 当日涨幅3%-9%' },
    { name: 'low_pe', description: '低PE策略 - PE<15' },
    { name: 'small_cap', description: '小市值 - 市值20-100亿' },
  ]

  return (
    <div>
      <Card title="智能选股" className="mb-4">
        <div className="mb-4">
          <Radio.Group
            value={useCustom ? 'custom' : 'strategy'}
            onChange={(e) => setUseCustom(e.target.value === 'custom')}
          >
            <Radio.Button value="strategy">策略选股</Radio.Button>
            <Radio.Button value="custom">自定义条件</Radio.Button>
          </Radio.Group>
        </div>

        {!useCustom ? (
          <div className="mb-4">
            <h4 className="font-semibold mb-2">选择策略</h4>
            <Radio.Group
              value={strategy}
              onChange={(e) => setStrategy(e.target.value)}
              optionType="button"
              buttonStyle="solid"
            >
              {strategyOptions.map((s) => (
                <Radio.Button key={s.name} value={s.name}>
                  {s.description.split(' - ')[0]}
                </Radio.Button>
              ))}
            </Radio.Group>
            <div className="mt-2 text-gray-500 text-sm">
              {strategyOptions.find((s) => s.name === strategy)?.description}
            </div>
          </div>
        ) : (
          <div className="mb-4">
            <h4 className="font-semibold mb-4">自定义筛选条件</h4>
            <Row gutter={[24, 16]}>
              <Col span={12}>
                <div className="mb-2">PE范围: {filters.pe_min} - {filters.pe_max}</div>
                <Slider
                  range
                  min={0}
                  max={100}
                  value={[filters.pe_min, filters.pe_max]}
                  onChange={([min, max]) => setFilters({ ...filters, pe_min: min, pe_max: max })}
                />
              </Col>
              <Col span={12}>
                <div className="mb-2">PB范围: {filters.pb_min} - {filters.pb_max}</div>
                <Slider
                  range
                  min={0}
                  max={20}
                  step={0.5}
                  value={[filters.pb_min, filters.pb_max]}
                  onChange={([min, max]) => setFilters({ ...filters, pb_min: min, pb_max: max })}
                />
              </Col>
              <Col span={12}>
                <div className="mb-2">市值范围(亿): {filters.market_cap_min} - {filters.market_cap_max}</div>
                <Slider
                  range
                  min={0}
                  max={10000}
                  step={10}
                  value={[filters.market_cap_min, filters.market_cap_max]}
                  onChange={([min, max]) => setFilters({ ...filters, market_cap_min: min, market_cap_max: max })}
                />
              </Col>
            </Row>
          </div>
        )}

        <Divider />

        <Button type="primary" onClick={() => refetch()} loading={isLoading}>
          开始选股
        </Button>
      </Card>

      {/* 选股结果 */}
      <Card title={`选股结果 ${stocks?.length ? `(${stocks.length}只)` : ''}`}>
        <Spin spinning={isLoading}>
          <StockTable
            data={stocks || []}
            showScore
            scoreField="score"
          />
        </Spin>
      </Card>
    </div>
  )
}
