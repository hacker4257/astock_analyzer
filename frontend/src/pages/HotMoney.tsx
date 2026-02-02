import { useState } from 'react'
import { Card, DatePicker, Button, Row, Col, Statistic, Table, Tag, Spin } from 'antd'
import { useQuery } from '@tanstack/react-query'
import dayjs from 'dayjs'
import { getDragonTiger, getDragonTigerSummary } from '../services/api'
import type { DragonTiger } from '../types'

export default function HotMoney() {
  const [date, setDate] = useState<string>(dayjs().format('YYYY-MM-DD'))

  const { data: dragonTiger, isLoading, refetch } = useQuery({
    queryKey: ['dragonTiger', date],
    queryFn: () => getDragonTiger(date),
    enabled: false,
  })

  const { data: summary } = useQuery({
    queryKey: ['dragonTigerSummary', date],
    queryFn: () => getDragonTigerSummary(date),
    enabled: !!dragonTiger,
  })

  const columns = [
    {
      title: '代码',
      dataIndex: 'symbol',
      key: 'symbol',
      width: 80,
    },
    {
      title: '名称',
      dataIndex: 'name',
      key: 'name',
      width: 100,
    },
    {
      title: '收盘价',
      dataIndex: 'close',
      key: 'close',
      width: 80,
      render: (v: number) => v?.toFixed(2),
    },
    {
      title: '涨跌幅',
      dataIndex: 'pct_change',
      key: 'pct_change',
      width: 80,
      render: (v: number) => (
        <span className={v > 0 ? 'text-up' : v < 0 ? 'text-down' : ''}>
          {v > 0 ? '+' : ''}{v?.toFixed(2)}%
        </span>
      ),
    },
    {
      title: '净买入',
      dataIndex: 'net_buy',
      key: 'net_buy',
      width: 100,
      sorter: (a: DragonTiger, b: DragonTiger) => (a.net_buy || 0) - (b.net_buy || 0),
      render: (v: number) => {
        if (!v) return '-'
        const yi = v / 100000000
        const color = v > 0 ? 'text-up' : 'text-down'
        return <span className={color}>{yi.toFixed(2)}亿</span>
      },
    },
    {
      title: '买入额',
      dataIndex: 'buy_amount',
      key: 'buy_amount',
      width: 90,
      render: (v: number) => v ? `${(v / 100000000).toFixed(2)}亿` : '-',
    },
    {
      title: '卖出额',
      dataIndex: 'sell_amount',
      key: 'sell_amount',
      width: 90,
      render: (v: number) => v ? `${(v / 100000000).toFixed(2)}亿` : '-',
    },
    {
      title: '上榜原因',
      dataIndex: 'reason',
      key: 'reason',
      width: 150,
      ellipsis: true,
    },
    {
      title: '信号',
      dataIndex: 'signal',
      key: 'signal',
      width: 90,
      render: (v: string) => {
        const colorMap: Record<string, string> = {
          '强势买入': 'success',
          '买入': 'processing',
          '中性': 'default',
          '卖出': 'warning',
          '强势卖出': 'error',
        }
        return <Tag color={colorMap[v] || 'default'}>{v}</Tag>
      },
    },
  ]

  return (
    <div>
      <Card title="游资跟踪分析" className="mb-4">
        <div className="flex items-center gap-4 mb-4">
          <DatePicker
            value={dayjs(date)}
            onChange={(d) => d && setDate(d.format('YYYY-MM-DD'))}
            disabledDate={(current) => current && current > dayjs().endOf('day')}
          />
          <Button type="primary" onClick={() => refetch()} loading={isLoading}>
            开始分析
          </Button>
        </div>

        <div className="bg-amber-50 p-4 rounded-lg">
          <h4 className="font-semibold mb-2">知名游资席位</h4>
          <Row gutter={16}>
            <Col span={4}><Tag color="red">拉萨系</Tag> 激进风格</Col>
            <Col span={4}><Tag color="orange">苏州系</Tag> 稳健风格</Col>
            <Col span={4}><Tag color="blue">上海系</Tag> 混合风格</Col>
            <Col span={4}><Tag color="green">深圳系</Tag> 激进风格</Col>
            <Col span={4}><Tag color="purple">杭州系</Tag> 稳健风格</Col>
          </Row>
        </div>
      </Card>

      {/* 统计卡片 */}
      {summary && (
        <Row gutter={16} className="mb-4">
          <Col span={6}>
            <Card>
              <Statistic title="上榜股票数" value={summary.total_stocks || 0} suffix="只" />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="净买入股票"
                value={summary.net_buy_stocks || 0}
                suffix="只"
                valueStyle={{ color: '#22c55e' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="净卖出股票"
                value={summary.net_sell_stocks || 0}
                suffix="只"
                valueStyle={{ color: '#ef4444' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="总净买入"
                value={(summary.total_net_buy || 0) / 100000000}
                precision={2}
                suffix="亿"
                valueStyle={{ color: (summary.total_net_buy || 0) > 0 ? '#22c55e' : '#ef4444' }}
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* 龙虎榜表格 */}
      <Card title="龙虎榜数据">
        <Spin spinning={isLoading}>
          <Table
            columns={columns}
            dataSource={dragonTiger || []}
            rowKey="symbol"
            pagination={{ pageSize: 20 }}
            size="small"
            scroll={{ x: 1000 }}
          />
        </Spin>
      </Card>
    </div>
  )
}
