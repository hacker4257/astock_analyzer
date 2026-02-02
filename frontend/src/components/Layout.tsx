import { useState } from 'react'
import { Layout as AntLayout, Menu, Input, theme } from 'antd'
import { useNavigate, useLocation } from 'react-router-dom'
import {
  DashboardOutlined,
  RocketOutlined,
  DollarOutlined,
  SearchOutlined,
  LineChartOutlined,
  WarningOutlined,
  StockOutlined,
} from '@ant-design/icons'

const { Header, Sider, Content } = AntLayout

interface LayoutProps {
  children: React.ReactNode
}

const menuItems = [
  { key: '/', icon: <DashboardOutlined />, label: '首页概览' },
  { key: '/limit-up', icon: <RocketOutlined />, label: '涨停预测' },
  { key: '/hot-money', icon: <DollarOutlined />, label: '游资跟踪' },
  { key: '/select', icon: <SearchOutlined />, label: '智能选股' },
  { key: '/buy-signal', icon: <LineChartOutlined />, label: '买入信号' },
  { key: '/risk', icon: <WarningOutlined />, label: '跌停预警' },
]

export default function Layout({ children }: LayoutProps) {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const { token } = theme.useToken()

  const handleSearch = (value: string) => {
    if (value.trim()) {
      navigate(`/stock/${value.trim()}`)
    }
  }

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider
        collapsible
        collapsed={collapsed}
        onCollapse={setCollapsed}
        style={{
          background: token.colorBgContainer,
          borderRight: `1px solid ${token.colorBorderSecondary}`,
        }}
      >
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderBottom: `1px solid ${token.colorBorderSecondary}`,
          }}
        >
          <StockOutlined style={{ fontSize: 24, color: token.colorPrimary }} />
          {!collapsed && (
            <span
              style={{
                marginLeft: 8,
                fontSize: 16,
                fontWeight: 600,
                color: token.colorText,
              }}
            >
              A股分析
            </span>
          )}
        </div>
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ borderRight: 0 }}
        />
      </Sider>
      <AntLayout>
        <Header
          style={{
            padding: '0 24px',
            background: token.colorBgContainer,
            borderBottom: `1px solid ${token.colorBorderSecondary}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div style={{ fontSize: 18, fontWeight: 600 }}>A股智能分析系统</div>
          <Input.Search
            placeholder="输入股票代码或名称"
            allowClear
            onSearch={handleSearch}
            style={{ width: 300 }}
          />
        </Header>
        <Content
          style={{
            margin: 24,
            padding: 24,
            background: token.colorBgContainer,
            borderRadius: token.borderRadius,
            minHeight: 280,
            overflow: 'auto',
          }}
        >
          {children}
        </Content>
      </AntLayout>
    </AntLayout>
  )
}
