import { Progress, Tag } from 'antd'
import clsx from 'clsx'

interface ScoreCardProps {
  title: string
  score: number
  maxScore?: number
  type?: 'score' | 'risk'
  size?: 'small' | 'default' | 'large'
}

export default function ScoreCard({
  title,
  score,
  maxScore = 100,
  type = 'score',
  size = 'default',
}: ScoreCardProps) {
  const percent = (score / maxScore) * 100

  const getColor = () => {
    if (type === 'risk') {
      // 风险：越高越红
      if (percent >= 60) return '#ef4444'
      if (percent >= 40) return '#f59e0b'
      return '#22c55e'
    } else {
      // 评分：越高越绿
      if (percent >= 70) return '#22c55e'
      if (percent >= 50) return '#f59e0b'
      return '#ef4444'
    }
  }

  const getStatus = () => {
    if (type === 'risk') {
      if (percent >= 60) return '高风险'
      if (percent >= 40) return '中风险'
      return '低风险'
    } else {
      if (percent >= 70) return '推荐'
      if (percent >= 50) return '一般'
      return '谨慎'
    }
  }

  const sizeClass = {
    small: 'p-2',
    default: 'p-4',
    large: 'p-6',
  }

  return (
    <div
      className={clsx(
        'bg-white rounded-lg border border-gray-100 card-hover',
        sizeClass[size]
      )}
    >
      <div className="flex justify-between items-center mb-2">
        <span className="text-gray-600 text-sm">{title}</span>
        <Tag color={getColor()}>{getStatus()}</Tag>
      </div>
      <div className="text-2xl font-bold mb-2" style={{ color: getColor() }}>
        {score.toFixed(1)}
      </div>
      <Progress
        percent={percent}
        showInfo={false}
        strokeColor={getColor()}
        size="small"
      />
    </div>
  )
}
