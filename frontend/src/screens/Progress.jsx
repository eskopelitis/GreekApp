import { useEffect, useState } from 'react'
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell, CartesianGrid } from 'recharts'
import api from '../api'
import Ring from '../components/kit/Ring'

const ACCENTS = ['#C8492B', '#B0823A', '#2E6E78', '#6E7A3C', '#A2351E', '#7FB3B8']

export default function Progress() {
  const [p, setP] = useState(null)

  useEffect(() => { api.curriculumProgress().then(setP).catch(() => setP({ status: 'error' })) }, [])

  if (!p) return <div className="spinner" />
  if (p.status === 'error') return <div className="empty"><div className="big">◴</div>Progress is unavailable. Is the backend running?</div>

  const sections = p.section_cards || []
  const grad = p.graduation || {}
  const readiness = Math.round(grad.overall_readiness ?? p.overall_progress ?? 0)
  const chartData = sections.map((s) => ({ name: (s.title || s.key || '').slice(0, 10), progress: Math.round(s.progress || 0), key: s.key }))

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">Progress · Πρόοδος</div>
          <h1>Where you <span style={{ color: 'var(--terra)' }}>stand</span></h1>
          <p className="sub">A deterministic read of your mastery across every CEFR skill — no streak math, just signal.</p>
        </div>
        <div className="card raise" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <Ring value={readiness} size={84} stroke={9}><div className="ring-num">{readiness}%</div></Ring>
          <div>
            <div className="tag-level">{p.level || 'A1'} → {p.next_level || grad.next_level || 'A2'}</div>
            <div className="muted" style={{ fontSize: '0.8rem', marginTop: 4 }}>{grad.eligible_to_graduate ? 'Ready for level check' : 'building toward gate'}</div>
          </div>
        </div>
      </div>

      <div className="card pad-lg" style={{ marginBottom: '1.2rem' }}>
        <div className="card-eyebrow">Mastery by skill</div>
        {chartData.length === 0 ? <p className="muted">No section data yet.</p> : (
          <div style={{ width: '100%', height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={chartData} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(33,27,22,0.08)" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 12, fill: '#8B7E6E' }} axisLine={false} tickLine={false} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#8B7E6E' }} axisLine={false} tickLine={false} />
                <Tooltip cursor={{ fill: 'rgba(176,130,58,0.08)' }}
                  contentStyle={{ borderRadius: 12, border: '1px solid rgba(33,27,22,0.1)', fontFamily: 'Hanken Grotesk, sans-serif' }} />
                <Bar dataKey="progress" radius={[6, 6, 0, 0]}>
                  {chartData.map((_, i) => <Cell key={i} fill={ACCENTS[i % ACCENTS.length]} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      <div className="grid cols-3">
        {sections.map((s, i) => (
          <div className="card" key={i}>
            <div className="spread">
              <h3 className="headline" style={{ fontSize: '1.2rem' }}>{s.title || s.key}</h3>
              <span className="tnum" style={{ fontFamily: 'var(--serif)', fontSize: '1.3rem' }}>{Math.round(s.progress || 0)}%</span>
            </div>
            <div className="bar" style={{ marginTop: 10 }}><span style={{ width: `${Math.round(s.progress || 0)}%` }} /></div>
            {s.weak_count > 0 && <div className="muted" style={{ fontSize: '0.8rem', marginTop: 8 }}>{s.weak_count} weak concept{s.weak_count > 1 ? 's' : ''}</div>}
            {s.recommended_next_lesson?.label && <div className="chip" style={{ marginTop: 10 }}>Next: {s.recommended_next_lesson.label}</div>}
          </div>
        ))}
      </div>

      <div className="grid cols-2" style={{ marginTop: '1.2rem' }}>
        <div className="card">
          <div className="card-eyebrow">Graduation checklist · {grad.next_level || 'A2'}</div>
          {(grad.next_steps || grad.missing_requirements || []).slice(0, 6).map((r, i) => (
            <div className="lrow" key={i}><span className="lead">{grad.eligible_to_graduate ? '✓' : '○'}</span><span>{r}</span></div>
          ))}
          {(grad.next_steps || grad.missing_requirements || []).length === 0 && <p className="muted">All requirements met — attempt the level check.</p>}
        </div>
        <div className="card">
          <div className="card-eyebrow">Recent</div>
          {(p.recent_wins || []).slice(0, 3).map((w, i) => (
            <div className="lrow" key={`w${i}`}><span className="lead">✦</span><span style={{ flex: 1 }}>{w}</span><span className="pillbadge win">win</span></div>
          ))}
          {(p.recent_mistakes || []).slice(0, 3).map((m, i) => (
            <div className="lrow" key={`m${i}`}><span className="lead">△</span><span style={{ flex: 1 }}>{m}</span><span className="pillbadge weak">fix</span></div>
          ))}
          {(p.recent_wins || []).length === 0 && (p.recent_mistakes || []).length === 0 && <p className="muted">Practise to see your recent results here.</p>}
        </div>
      </div>
    </div>
  )
}
