import { useEffect, useRef } from 'react'

export default function ScoreRing({ score = 0, size = 140, strokeWidth = 10, animate = true }) {
  const circleRef = useRef(null)
  const radius = (size - strokeWidth * 2) / 2
  const circumference = 2 * Math.PI * radius
  const cx = size / 2
  const cy = size / 2

  const clampedScore = Math.min(100, Math.max(0, score))
  const offset = circumference - (clampedScore / 100) * circumference

  const color = clampedScore >= 85
    ? '#34C759'
    : clampedScore >= 60
    ? '#0071E3'
    : '#FF3B30'

  const glowColor = clampedScore >= 85
    ? 'rgba(52,199,89,0.22)'
    : clampedScore >= 60
    ? 'rgba(0,113,227,0.22)'
    : 'rgba(255,59,48,0.22)'

  useEffect(() => {
    if (!circleRef.current || !animate) return
    const el = circleRef.current
    el.style.transition = 'none'
    el.style.strokeDashoffset = circumference
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        el.style.transition = 'stroke-dashoffset 1.2s cubic-bezier(0.34, 1.2, 0.64, 1)'
        el.style.strokeDashoffset = offset
      })
    })
  }, [score, animate, offset, circumference])

  return (
    <div className="score-ring-wrap">
      <svg
        width={size}
        height={size}
        className="score-ring-svg"
        style={{ filter: `drop-shadow(0 0 12px ${glowColor})` }}
      >
        {/* Background track */}
        <circle
          cx={cx} cy={cy} r={radius}
          fill="none"
          stroke="rgba(0,0,0,0.08)"
          strokeWidth={strokeWidth}
        />
        {/* Score arc */}
        <circle
          ref={circleRef}
          cx={cx} cy={cy} r={radius}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={animate ? circumference : offset}
          transform={`rotate(-90 ${cx} ${cy})`}
          style={{ transition: 'stroke-dashoffset 1.2s cubic-bezier(0.34,1.2,0.64,1)' }}
        />
        {/* Score text */}
        <text
          x={cx} y={cy - 6}
          textAnchor="middle"
          className="score-ring-value"
          fill={color}
        >
          {Math.round(clampedScore)}
        </text>
        <text
          x={cx} y={cy + 14}
          textAnchor="middle"
          className="score-ring-label"
          fill="#86868B"
        >
          SCORE
        </text>
      </svg>
    </div>
  )
}
