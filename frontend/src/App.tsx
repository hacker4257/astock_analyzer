import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import LimitUp from './pages/LimitUp'
import HotMoney from './pages/HotMoney'
import StockSelect from './pages/StockSelect'
import BuySignal from './pages/BuySignal'
import RiskWarning from './pages/RiskWarning'
import StockDetail from './pages/StockDetail'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/limit-up" element={<LimitUp />} />
        <Route path="/hot-money" element={<HotMoney />} />
        <Route path="/select" element={<StockSelect />} />
        <Route path="/buy-signal" element={<BuySignal />} />
        <Route path="/risk" element={<RiskWarning />} />
        <Route path="/stock/:symbol" element={<StockDetail />} />
      </Routes>
    </Layout>
  )
}

export default App
