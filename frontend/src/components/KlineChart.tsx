import { useMemo } from 'react'
import ReactECharts from 'echarts-for-react'
import type { KlineData } from '../types'

interface KlineChartProps {
  data: KlineData[]
  title?: string
  height?: number
}

export default function KlineChart({ data, title, height = 400 }: KlineChartProps) {
  const option = useMemo(() => {
    if (!data || data.length === 0) {
      return {}
    }

    const dates = data.map((item) => item.date)
    const klineData = data.map((item) => [item.open, item.close, item.low, item.high])
    const volumes = data.map((item) => item.volume)

    return {
      title: title
        ? {
            text: title,
            left: 'center',
            textStyle: { fontSize: 14 },
          }
        : undefined,
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross',
        },
        formatter: (params: any[]) => {
          const kline = params.find((p) => p.seriesName === 'K线')
          const vol = params.find((p) => p.seriesName === '成交量')
          if (!kline) return ''

          const [open, close, low, high] = kline.data
          const change = ((close - open) / open * 100).toFixed(2)
          const color = close >= open ? '#ef4444' : '#22c55e'

          return `
            <div style="padding: 8px;">
              <div style="font-weight: bold; margin-bottom: 8px;">${kline.axisValue}</div>
              <div>开盘: <span style="color: ${color}">${open.toFixed(2)}</span></div>
              <div>收盘: <span style="color: ${color}">${close.toFixed(2)}</span></div>
              <div>最高: <span style="color: ${color}">${high.toFixed(2)}</span></div>
              <div>最低: <span style="color: ${color}">${low.toFixed(2)}</span></div>
              <div>涨跌: <span style="color: ${color}">${change}%</span></div>
              ${vol ? `<div>成交量: ${(vol.data / 10000).toFixed(0)}万</div>` : ''}
            </div>
          `
        },
      },
      grid: [
        { left: '10%', right: '10%', top: 60, height: '50%' },
        { left: '10%', right: '10%', top: '70%', height: '16%' },
      ],
      xAxis: [
        {
          type: 'category',
          data: dates,
          boundaryGap: false,
          axisLine: { lineStyle: { color: '#ddd' } },
          axisTick: { show: false },
          axisLabel: { fontSize: 10 },
        },
        {
          type: 'category',
          gridIndex: 1,
          data: dates,
          boundaryGap: false,
          axisLine: { lineStyle: { color: '#ddd' } },
          axisTick: { show: false },
          axisLabel: { show: false },
        },
      ],
      yAxis: [
        {
          scale: true,
          splitLine: { lineStyle: { color: '#eee' } },
          axisLabel: { fontSize: 10 },
        },
        {
          scale: true,
          gridIndex: 1,
          splitNumber: 2,
          axisLabel: { show: false },
          splitLine: { show: false },
        },
      ],
      dataZoom: [
        {
          type: 'inside',
          xAxisIndex: [0, 1],
          start: 50,
          end: 100,
        },
        {
          show: true,
          xAxisIndex: [0, 1],
          type: 'slider',
          bottom: 10,
          start: 50,
          end: 100,
          height: 20,
        },
      ],
      series: [
        {
          name: 'K线',
          type: 'candlestick',
          data: klineData,
          itemStyle: {
            color: '#ef4444',
            color0: '#22c55e',
            borderColor: '#ef4444',
            borderColor0: '#22c55e',
          },
        },
        {
          name: '成交量',
          type: 'bar',
          xAxisIndex: 1,
          yAxisIndex: 1,
          data: volumes,
          itemStyle: {
            color: (params: any) => {
              const idx = params.dataIndex
              const item = data[idx]
              return item.close >= item.open ? '#ef4444' : '#22c55e'
            },
          },
        },
      ],
    }
  }, [data, title])

  if (!data || data.length === 0) {
    return (
      <div
        style={{
          height,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#999',
        }}
      >
        暂无数据
      </div>
    )
  }

  return <ReactECharts option={option} style={{ height }} />
}
