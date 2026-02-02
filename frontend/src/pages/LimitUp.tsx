import { useState } from 'react'
import { Card, DatePicker, Button, Row, Col, Statistic, Table, Tag, Spin } from 'antd'
import { useQuery } from '@tanstack/react-query'
import dayjs from 'dayjs'
import { getLimitUpPrediction, getLimitUpStats } from '../services/api'
import type { LimitUpPrediction } from '../types'

export default function LimitUp() {
  const [date, setDate] = useState<string>(dayjs().format('YYYY-MM-DD'))

  const { data: predictions, isLoading: loadingPredictions, refetch } = useQuery({
    queryKey: ['limitUp', date],
    queryFn: () => getLimitUpPrediction(date, 30),
    enabled: false,
  })

  const { data: stats, isLoading: loadingStats } = useQuery({
    queryKey: ['limitUpStats', date],
    queryFn: () => getLimitUpStats(date),
    enabled: !!predictions,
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
      title: '现价',
      dataIndex: 'price',
      key: 'price',
      width: 70,
      render: (v: number) => v?.toFixed(2),
    },
    {
      title: '涨跌幅',
      dataIndex: 'pct_change',
      key: 'pct_change',
      width: 80,
      render: (v: number) => (
        <span className={v > 0 ? 'text-up' : 'text-down'}>
          {v > 0 ? '+' : ''}{v?.toFixed(2)}%
        </span>
      ),
    },
    {
      title: '换手率',
      dataIndex: 'turnover_rate',
      key: 'turnover_rate',
      width: 80,
      render: (v: number) => `${v?.toFixed(2)}%`,
    },
    {
      title: '连板',
      dataIndex: 'continuous_limit',
      key: 'continuous_limit',
      width: 60,
      render: (v: number) => v > 1 ? <Tag color="red">{v}板</Tag> : '-',
    },
    {
      title: '行业',
      dataIndex: 'industry',
      key: 'industry',
      width: 100,
      ellipsis: true,
    },
    {
      title: '综合评分',
      dataIndex: 'total_score',
      key: 'total_score',
      width: 90,
      sorter: (a: LimitUpPrediction, b: LimitUpPrediction) => a.total_score - b.total_score,
      defaultSortOrder: 'descend' as const,
      render: (v: number) => {
        let color = 'default'
        if (v >= 70) color = 'success'
        else if (v >= 50) color = 'warning'
        else color = 'error'
        return <Tag color={color}>{v?.toFixed(1)}</Tag>
      },
    },
    {
      title: '预测',
      dataIndex: 'prediction',
      key: 'prediction',
      width: 90,
      render: (v: string) => {
        const colorMap: Record<string, string> = {
          '强烈推荐': 'success',
          '推荐关注': 'processing',
          '一般': 'default',
          '谨慎': 'warning',
          '不推荐': 'error',
        }
        return <Tag color={colorMap[v] || 'default'}>{v}</Tag>
      },
    },
  ]

  const scoreColumns = [
    { title: '涨幅(30%)', dataIndex: 'score_price_change', render: (v: number) => v?.toFixed(1) },
    { title: '量比(25%)', dataIndex: 'score_volume_ratio', render: (v: number) => v?.toFixed(1) },
    { title: '换手(20%)', dataIndex: 'score_turnover_rate', render: (v: number) => v?.toFixed(1) },
    { title: '封单(15%)', dataIndex: 'score_seal_amount', render: (v: number) => v?.toFixed(1) },
    { title: '技术(10%)', dataIndex: 'score_technical', render: (v: number) => v?.toFixed(1) },
  ]

  return (
    <div>
      <Card title="涨停预测分析" className="mb-4">
        <div className="flex items-center gap-4 mb-4">
          <DatePicker
            value={dayjs(date)}
            onChange={(d) => d && setDate(d.format('YYYY-MM-DD'))}
            disabledDate={(current) => current && current > dayjs().endOf('day')}
          />
          <Button type="primary" onClick={() => refetch()} loading={loadingPredictions}>
            开始分析
          </Button>
        </div>

        <div className="bg-gray-50 p-4 rounded-lg mb-4">
          <h4 className="font-semibold mb-2">五维评分系统</h4>
          <Row gutter={16}>
            <Col span={4}><div className="text-center"><div className="text-lg font-bold text-red-500">30%</div><div className="text-xs text-gray-500">涨幅得分</div></div></Col>
            <Col span={4}><div className="text-center"><div className="text-lg font-bold text-orange-500">25%</div><div className="text-xs text-gray-500">量比得分</div></div></Col>
            <Col span={4}><div className="text-center"><div className="text-lg font-bold text-yellow-500">20%</div><div className="text-xs text-gray-500">换手率</div></div></Col>
            <Col span={4}><div className="text-center"><div className="text-lg font-bold text-green-500">15%</div><div className="text-xs text-gray-500">封单金额</div></div></Col>
            <Col span={4}><div className="text-center"><div className="text-lg font-bold text-blue-500">10%</div><div className="text-xs text-gray-500">技术面</div></div></Col>
          </Row>
        </div>
      </Card>

      {/* 统计卡片 */}
      {stats && (
        <Row gutter={16} className="mb-4">
          <Col span={6}>
            <Card>
              <Statistic title="涨停总数" value={stats.total_count || 0} suffix="只" />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic title="首板数量" value={stats.first_seal_count || 0} suffix="只" />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic title="连板数量" value={stats.continuous_count || 0} suffix="只" />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="平均换手率"
                value={stats.avg_turnover_rate || 0}
                precision={2}
                suffix="%"
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* 预测结果表格 */}
      <Card title="预测结果">
        <Spin spinning={loadingPredictions}>
          <Table
            columns={columns}
            dataSource={predictions || []}
            rowKey="symbol"
            pagination={{ pageSize: 20 }}
            size="small"
            scroll={{ x: 1000 }}
            expandable={{
              expandedRowRender: (record) => (
                <div className="bg-gray-50 p-2 rounded">
                  <span className="text-gray-500 mr-4">评分详情:</span>
                  {scoreColumns.map((col) => (
                    <span key={col.dataIndex} className="mr-4">
                      {col.title}: <strong>{col.render((record as any)[col.dataIndex])}</strong>
                    </span>
                  ))}
                </div>
              ),
            }}
          />
        </Spin>
      </Card>
    </div>
  )
}
