import { useEffect, useMemo, useState } from 'react'
import api from '../api'
import PlayButton from '../components/kit/PlayButton'

const hasGreek = (s) => /[Ͱ-Ͽ]/.test(String(s || ''))

function ExampleRow({ ex, id }) {
  if (typeof ex === 'string') {
    return (
      <div className="lrow">
        <span className={hasGreek(ex) ? 'greek' : ''} style={{ flex: 1 }}>{ex}</span>
        {hasGreek(ex) && <PlayButton text={ex} itemId={id} label="" className="btn btn-ghost btn-sm" />}
      </div>
    )
  }
  const gk = ex.greek || ex.el || ex.example_el || ex.text || ''
  const en = ex.english || ex.en || ex.translation || ex.example_en || ''
  return (
    <div className="lrow">
      <div style={{ flex: 1 }}>
        {gk && <div className="greek" style={{ fontSize: '1.1rem' }}>{gk}</div>}
        {en && <div className="muted" style={{ fontSize: '0.85rem' }}>{en}</div>}
      </div>
      {gk && <PlayButton text={gk} itemId={id} label="" className="btn btn-ghost btn-sm" />}
    </div>
  )
}

function SectionBody({ data }) {
  if (Array.isArray(data)) {
    return <div>{data.map((ex, i) => <ExampleRow key={i} ex={ex} id={`gx-${i}`} />)}</div>
  }
  if (data && typeof data === 'object') {
    const desc = data.description || data.explanation || data.summary || data.note
    const rules = data.rules || data.points || data.notes
    const examples = data.examples || data.sentences
    const otherArrays = Object.entries(data).filter(([k, v]) => Array.isArray(v) && !['rules', 'points', 'notes', 'examples', 'sentences'].includes(k))
    return (
      <div>
        {desc && <p style={{ marginBottom: '1rem', color: 'var(--ink-2)' }}>{desc}</p>}
        {Array.isArray(rules) && rules.length > 0 && (
          <div style={{ marginBottom: '1rem' }}>
            {rules.map((r, i) => <div className="lrow" key={i}><span className="lead">§</span><span>{typeof r === 'string' ? r : (r.text || r.rule || JSON.stringify(r))}</span></div>)}
          </div>
        )}
        {Array.isArray(examples) && examples.length > 0 && (
          <>
            <div className="card-eyebrow">Examples</div>
            {examples.map((ex, i) => <ExampleRow key={i} ex={ex} id={`ge-${i}`} />)}
          </>
        )}
        {otherArrays.map(([k, v]) => (
          <div key={k} style={{ marginTop: '1rem' }}>
            <div className="card-eyebrow">{k.replace(/_/g, ' ')}</div>
            {v.map((ex, i) => <ExampleRow key={i} ex={ex} id={`g-${k}-${i}`} />)}
          </div>
        ))}
      </div>
    )
  }
  return <p className="muted">{String(data)}</p>
}

export default function Grammar() {
  const [data, setData] = useState(null)
  const [active, setActive] = useState('')

  useEffect(() => { api.grammar().then(setData).catch(() => setData({})) }, [])
  const sections = useMemo(() => (data ? Object.entries(data) : []), [data])
  useEffect(() => { if (!active && sections.length) setActive(sections[0][0]) }, [sections, active])

  const current = data?.[active]
  const title = (v, k) => (v && v.title) || k.replace(/_/g, ' ')

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">Grammar · Γραμματική</div>
          <h1>The <span style={{ color: 'var(--terra)' }}>machinery</span></h1>
          <p className="sub">Cases, genders, tenses — with spoken examples so the rules live in your ear, not just on the page.</p>
        </div>
      </div>

      {!data ? <div className="spinner" /> : sections.length === 0 ? (
        <div className="empty"><div className="big">Ω</div>No grammar loaded.</div>
      ) : (
        <div className="split-2">
          <div className="card" style={{ position: 'sticky', top: '1rem' }}>
            <div className="card-eyebrow">Sections</div>
            <div className="stack">
              {sections.map(([k, v]) => (
                <button key={k} className={`nav-item${active === k ? ' active' : ''}`} style={{ borderRadius: 'var(--r1)' }} onClick={() => setActive(k)}>
                  <span style={{ textTransform: 'capitalize' }}>{title(v, k)}</span>
                </button>
              ))}
            </div>
          </div>
          <div className="card pad-lg">
            <h2 className="headline" style={{ fontSize: '1.6rem', textTransform: 'capitalize', marginBottom: '0.4rem' }}>{title(current, active)}</h2>
            <div className="meander" style={{ margin: '0.6rem 0 1.2rem' }} />
            <SectionBody data={current} />
          </div>
        </div>
      )}
    </div>
  )
}
