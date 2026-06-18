import { motion } from 'framer-motion'

/**
 * Animated circular progress ring with a lavender→aegean gradient stroke.
 * value: 0–100. Accessible via role="img" + aria-label.
 */
export default function ProgressRing({
  value = 0,
  size = 92,
  stroke = 9,
  label,
  sublabel,
  gradient = 'lav', // 'lav' | 'aegean'
  valueSuffix = '%',
  animated = false,
}) {
  const pct = Math.max(0, Math.min(100, Math.round(value)))
  const r = (size - stroke) / 2
  const circ = 2 * Math.PI * r
  const offset = circ * (1 - pct / 100)
  const gradId = `af-ring-${gradient}-${size}`
  const stops =
    gradient === 'aegean'
      ? ['#0EA5E9', '#0369A1']
      : ['#0EA5E9', '#16A34A']

  return (
    <div
      className="af-ring"
      style={{ width: size, height: size }}
      role="img"
      aria-label={`${label ? label + ': ' : ''}${pct}${valueSuffix}`}
    >
      <svg width={size} height={size} aria-hidden="true">
        <defs>
          <linearGradient id={gradId} x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor={stops[0]} />
            <stop offset="100%" stopColor={stops[1]} />
          </linearGradient>
        </defs>
        <circle className="af-ring-track" cx={size / 2} cy={size / 2} r={r} strokeWidth={stroke} />
        {animated ? (
          <motion.circle
            className="af-ring-fill"
            cx={size / 2}
            cy={size / 2}
            r={r}
            strokeWidth={stroke}
            stroke={`url(#${gradId})`}
            strokeDasharray={circ}
            initial={{ strokeDashoffset: circ }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}
          />
        ) : (
          <circle
            className="af-ring-fill"
            cx={size / 2}
            cy={size / 2}
            r={r}
            strokeWidth={stroke}
            stroke={`url(#${gradId})`}
            strokeDasharray={circ}
            strokeDashoffset={offset}
          />
        )}
      </svg>
      <div className="af-ring-center">
        <span className="af-ring-value" style={{ fontSize: size * 0.26 }}>
          {pct}
          <span style={{ fontSize: size * 0.15 }}>{valueSuffix}</span>
        </span>
        {sublabel && <span className="af-ring-label">{sublabel}</span>}
      </div>
    </div>
  )
}
