import { useEffect, useState } from 'react'
import api from '../api'
import PlayButton from '../components/kit/PlayButton'

const DIFFS = ['beginner', 'intermediate', 'advanced']

function flatten(data) {
  if (!data) return []
  if (Array.isArray(data)) return data
  if (typeof data === 'object') return Object.values(data).flatMap((v) => Array.isArray(v) ? v : [v])
  return []
}

export default function Sentences() {
  const [theme, setTheme] = useState('everyday life')
  const [diff, setDiff] = useState('beginner')
  const [generating, setGenerating] = useState(false)
  const [generated, setGenerated] = useState([])
  const [base, setBase] = useState([])

  useEffect(() => {
    Promise.all([
      api.savedSentences().then(flatten).catch(() => []),
      api.sentences().then(flatten).catch(() => []),
    ]).then(([saved, curr]) => setBase([...saved, ...curr]))
  }, [])

  const generate = async () => {
    setGenerating(true)
    try {
      const res = await api.generateSentences({ theme: theme.trim(), difficulty: diff, count: 5 })
      setGenerated((g) => [...(res.sentences || []), ...g])
    } catch { /* noop */ } finally { setGenerating(false) }
  }

  const all = [...generated, ...base]

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">Sentences · Φράσεις</div>
          <h1>Speak in <span style={{ color: 'var(--terra)' }}>phrases</span></h1>
          <p className="sub">Generate fresh, level-appropriate sentences on any theme — then drill them out loud.</p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1.2rem' }}>
        <div className="card-eyebrow">Generate sentences</div>
        <div className="row wrap" style={{ gap: '0.6rem' }}>
          <input className="input" style={{ flex: 1, minWidth: 200 }} value={theme} onChange={(e) => setTheme(e.target.value)}
            placeholder="theme — e.g. at the beach, family dinner…" onKeyDown={(e) => e.key === 'Enter' && generate()} />
          <div className="segmented">
            {DIFFS.map((d) => <button key={d} className={diff === d ? 'on' : ''} onClick={() => setDiff(d)}>{d}</button>)}
          </div>
          <button className="btn btn-primary" onClick={generate} disabled={generating}>{generating ? '…' : '✦ Generate'}</button>
        </div>
      </div>

      <div className="grid" style={{ gap: '0.8rem' }}>
        {all.length === 0 && <div className="empty"><div className="big">❝</div>Generate your first set above.</div>}
        {all.map((s, i) => (
          <div className="card rise" key={i} style={{ animationDelay: `${Math.min(i * 16, 240)}ms`, display: 'flex', justifyContent: 'space-between', gap: '1rem', alignItems: 'center' }}>
            <div>
              <div className="greek" style={{ fontSize: '1.45rem' }}>{s.greek}</div>
              {s.english && <div className="muted" style={{ marginTop: 2 }}>{s.english}</div>}
              {s.ipa && <div className="ipa" style={{ fontSize: '0.78rem', marginTop: 2 }}>/{s.ipa}/</div>}
            </div>
            <div className="row" style={{ gap: '0.4rem', flex: 'none' }}>
              <PlayButton text={s.greek} itemId={`s-${i}`} label="" className="btn btn-gold btn-sm" />
              <PlayButton text={s.greek} itemId={`ss-${i}`} slow label="" className="btn btn-ghost btn-sm" title="Slow" />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
