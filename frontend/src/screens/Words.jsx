import { useEffect, useMemo, useState } from 'react'
import api from '../api'
import { useApp } from '../store'
import PlayButton from '../components/kit/PlayButton'

const g = (it) => it.greek || it.word || ''
const e = (it) => it.english || it.english_meaning || it.meaning || ''

export default function Words() {
  const { state } = useApp()
  const [vocab, setVocab] = useState(state.vocabulary || {})
  const cats = useMemo(() => Object.keys(vocab || {}), [vocab])
  const [cat, setCat] = useState('')
  const [q, setQ] = useState('')

  useEffect(() => {
    if (!Object.keys(vocab).length) api.vocabulary().then(setVocab).catch(() => {})
  }, []) // eslint-disable-line
  useEffect(() => { if (!cat && cats.length) setCat(cats[0]) }, [cats, cat])

  const items = (vocab[cat] || []).filter((it) => {
    if (!q.trim()) return true
    const t = q.toLowerCase()
    return g(it).toLowerCase().includes(t) || e(it).toLowerCase().includes(t)
  })

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">Vocabulary · Λέξεις</div>
          <h1>Your <span style={{ color: 'var(--terra)' }}>lexicon</span></h1>
          <p className="sub">Browse by theme, hear every word in a native voice, and build the core 1,000.</p>
        </div>
      </div>

      <div className="spread wrap" style={{ marginBottom: '1.1rem', gap: '0.8rem' }}>
        <div className="segmented" style={{ flexWrap: 'wrap' }}>
          {cats.slice(0, 8).map((c) => <button key={c} className={cat === c ? 'on' : ''} onClick={() => setCat(c)}>{c}</button>)}
        </div>
        <input className="input" style={{ maxWidth: 240 }} value={q} onChange={(ev) => setQ(ev.target.value)} placeholder="Search words…" />
      </div>

      {cats.length === 0 ? <div className="spinner" /> : (
        <div className="grid cols-2">
          {items.map((it, i) => (
            <div className="word-card rise" key={i} style={{ animationDelay: `${Math.min(i * 18, 300)}ms` }}>
              <div>
                <div className="greek">{g(it)}</div>
                <div className="muted" style={{ fontSize: '0.9rem' }}>{e(it)}</div>
                {it.ipa && <div className="ipa" style={{ fontSize: '0.8rem' }}>/{it.ipa}/</div>}
              </div>
              <div className="row" style={{ gap: '0.4rem' }}>
                <PlayButton text={g(it)} itemId={`w-${cat}-${i}`} label="" className="btn btn-gold btn-sm" />
                <PlayButton text={g(it)} itemId={`ws-${cat}-${i}`} slow label="" className="btn btn-ghost btn-sm" title="Slow" />
              </div>
            </div>
          ))}
          {items.length === 0 && <div className="empty"><div className="big">∅</div>No words match “{q}”.</div>}
        </div>
      )}
    </div>
  )
}
