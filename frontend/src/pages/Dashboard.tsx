import { Card, Row, Col, Statistic, Typography } from 'antd'
import {
  RocketOutlined,
  DollarOutlined,
  SearchOutlined,
  LineChartOutlined,
  WarningOutlined,
  DatabaseOutlined,
} from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'

const { Title, Paragraph } = Typography

const features = [
  {
    key: 'limit-up',
    title: '涨停预测',
    icon: <RocketOutlined style={{ fontSize: 32, color: '#ef4444' }} />,
    description: '五维评分系统预测明日涨停股',
    path: '/limit-up',
    color: '#fef2f2',
  },
  {
    key: 'hot-money',
    title: '游资跟踪',
    icon: <DollarOutlined style={{ fontSize: 32, color: '#f59e0b' }} />,
    description: '龙虎榜数据深度分析，识别知名游资',
    path: '/hot-money',
    color: '#fffbeb',
  },
  {
    key: 'select',
    title: '智能选股',
    icon: <SearchOutlined style={{ fontSize: 32, color: '#3b82f6' }} />,
    description: '多策略筛选：价值/成长/动量/低PE',
    path: '/select',
    color: '#eff6ff',
  },
  {
    key: 'buy-signal',
    title: '买入信号',
    icon: <LineChartOutlined style={{ fontSize: 32, color: '#22c55e' }} />,
    description: '技术面+资金面+估值综合评分',
    path: '/buy-signal',
    color: '#f0fdf4',
  },
  {
    key: 'risk',
    title: '跌停预警',
    icon: <WarningOutlined style={{ fontSize: 32, color: '#ef4444' }} />,
    description: '风险评估，避免踩雷',
    path: '/risk',
    color: '#fef2f2',
  },
  {
    key: 'data',
    title: '数据源',
    icon: <DatabaseOutlined style={{ fontSize: 32, color: '#8b5cf6' }} />,
    description: 'akshare + efinance + baostock + yfinance',
    path: '/',
    color: '#f5f3ff',
  },
]

export default function Dashboard() {
  const navigate = useNavigate()

  return (
    <div>
      <div className="text-center mb-8">
        <Title level={2}>A股智能分析系统</Title>
        <Paragraph type="secondary">
          基于多数据源的智能分析工具，涵盖涨停预测、游资跟踪、智能选股等功能
        </Paragraph>
      </div>

      {/* 功能卡片 */}
      <Row gutter={[16, 16]}>
        {features.map((feature) => (
          <Col xs={24} sm={12} lg={8} key={feature.key}>
            <Card
              hoverable
              onClick={() => navigate(feature.path)}
              style={{ background: feature.color }}
              className="card-hover"
            >
              <div className="flex items-start gap-4">
                <div>{feature.icon}</div>
                <div>
                  <div className="text-lg font-semibold mb-1">{feature.title}</div>
                  <div className="text-gray-600 text-sm">{feature.description}</div>
                </div>
              </div>
            </Card>
          </Col>
        ))}
      </Row>

      {/* 系统架构 */}
      <Card title="系统架构" className="mt-6">
        <Row gutter={16}>
          <Col span={8}>
            <Card type="inner" title="数据层" size="small">
              <ul className="text-sm text-gray-600 list-disc list-inside">
                <li>akshare - 财务数据最全</li>
                <li>efinance - 实时行情最快</li>
                <li>baostock - 历史复权最准</li>
                <li>yfinance - 国际源稳定</li>
              </ul>
            </Card>
          </Col>
          <Col span={8}>
            <Card type="inner" title="业务层" size="small">
              <ul className="text-sm text-gray-600 list-disc list-inside">
                <li>涨停预测 - 五维评分</li>
                <li>游资跟踪 - 席位分析</li>
                <li>智能选股 - 多策略</li>
                <li>买入信号 - 综合评分</li>
                <li>跌停预警 - 风险评估</li>
              </ul>
            </Card>
          </Col>
          <Col span={8}>
            <Card type="inner" title="交互层" size="small">
              <ul className="text-sm text-gray-600 list-disc list-inside">
                <li>React + TypeScript</li>
                <li>Ant Design 组件库</li>
                <li>ECharts K线图表</li>
                <li>FastAPI 后端</li>
              </ul>
            </Card>
          </Col>
        </Row>
      </Card>

      {/* 统计数据 */}
      <Row gutter={16} className="mt-6">
        <Col span={6}>
          <Card>
            <Statistic title="数据源" value={4} suffix="个" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="功能模块" value={5} suffix="个" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="选股策略" value={5} suffix="种" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="评分维度" value={5} suffix="维" />
          </Card>
        </Col>
      </Row>
    </div>
  )
}
