import {
  AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts'
import FuturisticCard from '../futuristic/FuturisticCard'

const tooltipStyle = {
  backgroundColor: '#FFFFFF',
  border: '1px solid rgba(148,163,184,0.25)',
  borderRadius: '8px',
  boxShadow: '0 10px 24px rgba(15,23,42,0.08)',
  fontFamily: "'SF Pro Display', -apple-system, sans-serif",
  fontSize: '13px',
  color: '#111827',
}
const AXIS = '#64748B'
const GRID = 'rgba(148,163,184,0.22)'
const TICK = { fontFamily: "'SF Pro Display', sans-serif", fontSize: 11 }
const BLUE = '#0EA5E9'
const GREEN = '#22C55E'

export default function AnalyticsCharts({ stats }) {
  const dailyData = [...(stats?.daily_history || [])].reverse().map(d => ({
    date: d.date?.slice(5),
    score: Math.round(d.avg_score || 0),
  }))
  const catData = (stats?.by_category || []).map(c => ({
    name: c.category,
    score: Math.round(c.avg_score || 0),
  }))

  if (!dailyData.length && !catData.length) return null

  return (
    <>
      {dailyData.length > 0 && (
        <FuturisticCard animated={false} style={{ marginBottom: '1.5rem' }}>
          <div className="section-title">Daily score trend</div>
          <ResponsiveContainer width="100%" height={210}>
            <AreaChart data={dailyData}>
              <defs>
                <linearGradient id="scoreTrendFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={BLUE} stopOpacity={0.24} />
                  <stop offset="95%" stopColor={BLUE} stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke={GRID} />
              <XAxis dataKey="date" stroke={AXIS} tick={TICK} />
              <YAxis domain={[0, 100]} stroke={AXIS} tick={TICK} />
              <Tooltip contentStyle={tooltipStyle} formatter={v => [`${v}%`, 'Score']} />
              <Area
                type="monotone"
                dataKey="score"
                stroke={BLUE}
                fill="url(#scoreTrendFill)"
                strokeWidth={2.5}
                dot={{ fill: BLUE, r: 3 }}
                isAnimationActive={false}
              />
            </AreaChart>
          </ResponsiveContainer>
        </FuturisticCard>
      )}

      {catData.length > 0 && (
        <FuturisticCard animated={false}>
          <div className="section-title">Score by category</div>
          <ResponsiveContainer width="100%" height={210}>
            <BarChart data={catData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke={GRID} horizontal={false} />
              <XAxis type="number" domain={[0, 100]} stroke={AXIS} tick={TICK} />
              <YAxis type="category" dataKey="name" stroke={AXIS} tick={{ ...TICK, fill: AXIS }} width={80} />
              <Tooltip contentStyle={tooltipStyle} formatter={v => [`${v}%`, 'Avg Score']} />
              <Bar dataKey="score" fill={GREEN} radius={[0, 6, 6, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </FuturisticCard>
      )}
    </>
  )
}
