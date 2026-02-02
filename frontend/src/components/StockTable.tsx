import { Table, Tag } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import { useNavigate } from 'react-router-dom'
import type { Stock } from '../types'

interface StockTableProps {
  data: Stock[]
  loading?: boolean
  showScore?: boolean
  scoreField?: string
  pagination?: boolean | object
}

export default function StockTable({
  data,
  loading = false,
  showScore = false,
  scoreField = 'total_score',
  pagination = { pageSize: 20 },
}: StockTableProps) {
  const navigate = useNavigate()

  const formatPctChange = (value: number) => {
    if (value > 0) {
      return <span className="text-up">+{value.toFixed(2)}%</span>
    } else if (value < 0) {
      return <span className="text-down">{value.toFixed(2)}%</span>
    }
    return <span className="text-flat">{value.toFixed(2)}%</span>
  }

  const formatAmount = (value: number) => {
    if (!value) return '-'
    const yi = value / 100000000
    if (yi >= 1) {
      return `${yi.toFixed(2)}亿`
    }
    const wan = value / 10000
    return `${wan.toFixed(0)}万`
  }

  const columns: ColumnsType<Stock> = [
    {
      title: '代码',
      dataIndex: 'symbol',
      key: 'symbol',
      width: 80,
      render: (symbol: string) => (
        <a onClick={() => navigate(`/stock/${symbol}`)}>{symbol}</a>
      ),
    },
    {
      title: '名称',
      dataIndex: 'name',
      key: 'name',
      width: 100,
      ellipsis: true,
    },
    {
      title: '现价',
      dataIndex: 'price',
      key: 'price',
      width: 80,
      align: 'right',
      render: (price: number) => price?.toFixed(2) || '-',
    },
    {
      title: '涨跌幅',
      dataIndex: 'pct_change',
      key: 'pct_change',
      width: 90,
      align: 'right',
      sorter: (a, b) => (a.pct_change || 0) - (b.pct_change || 0),
      render: (value: number) => formatPctChange(value || 0),
    },
    {
      title: '成交额',
      dataIndex: 'amount',
      key: 'amount',
      width: 90,
      align: 'right',
      render: formatAmount,
    },
    {
      title: '换手率',
      dataIndex: 'turnover_rate',
      key: 'turnover_rate',
      width: 80,
      align: 'right',
      render: (value: number) => (value ? `${value.toFixed(2)}%` : '-'),
    },
    {
      title: 'PE',
      dataIndex: 'pe_ttm',
      key: 'pe_ttm',
      width: 70,
      align: 'right',
      render: (value: number) => (value ? value.toFixed(1) : '-'),
    },
    {
      title: 'PB',
      dataIndex: 'pb',
      key: 'pb',
      width: 60,
      align: 'right',
      render: (value: number) => (value ? value.toFixed(2) : '-'),
    },
  ]

  // 添加评分列
  if (showScore) {
    columns.push({
      title: '评分',
      dataIndex: scoreField,
      key: 'score',
      width: 80,
      align: 'center',
      sorter: (a: any, b: any) => (a[scoreField] || 0) - (b[scoreField] || 0),
      defaultSortOrder: 'descend',
      render: (value: number) => {
        if (!value) return '-'
        let color = 'default'
        if (value >= 70) color = 'success'
        else if (value >= 50) color = 'warning'
        else color = 'error'
        return <Tag color={color}>{value.toFixed(1)}</Tag>
      },
    })
  }

  return (
    <Table
      columns={columns}
      dataSource={data}
      loading={loading}
      rowKey="symbol"
      pagination={pagination}
      size="small"
      scroll={{ x: 800 }}
    />
  )
}
