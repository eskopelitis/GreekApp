import { useMemo, useState, useEffect } from 'react'

/**
 * BoldVoice-style sentence scorer.
 *
 * Renders the target sentence with every word tinted by its pronunciation
 * score (green / amber / red), shows a prominent GRADE, and lets the learner
 * tap any word to reveal *where inside the word* the sounds drifted — the
 * per-word phoneme breakdown plus plain-language coaching on how to fix it.
 *
 * Data comes straight from /api/analyze:
 *   score        overall 0–100
 *   wordScores   [{ text, score, status, phonemes:[{ref,user}], issues:[{detail}] }]
 */

// Same Greek-word definition the backend uses to split the phrase.
const GREEK = /[Α-Ωα-ωΆΈΉΊΌΎΏάέήίόύώϊΐϋΰΪΫ]+/

const COLORS = {
  good: 'var(--success)',
  warn: 'var(--gold)',
  weak: 'var(--error)',
}
const statusFor = (s) => (s >= 85 ? 'good' : s >= 60 ? 'warn' : 'weak')

function tokenize(text) {
  // Split into ordered tokens, marking which are Greek words so we can map
  // them positionally onto wordScores while keeping spaces/punctuation intact.
  const tokens = []
  const re = new RegExp(GREEK.source, 'g')
  let last = 0
  let m
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) tokens.push({ t: text.slice(last, m.index), greek: false })
    tokens.push({ t: m[0], greek: true })
    last = m.index + m[0].length
  }
  if (last < text.length) tokens.push({ t: text.slice(last), greek: false })
  return tokens
}

// One target sound: green when matched, red when wrong/dropped, amber when the
// learner inserted an extra sound that isn't in the target.
function SoundToken({ pair }) {
  const extra = pair.ref == null            // inserted sound (no target)
  const dropped = pair.user == null         // target sound not produced
  const wrong = !extra && !dropped && pair.user !== pair.ref
  const ok = !extra && !dropped && pair.user === pair.ref

  const color = ok ? 'var(--success)' : extra ? 'var(--gold)' : 'var(--error)'
  const label = extra ? pair.user : pair.ref

  return (
    <span
      title={
        ok ? `/${pair.ref}/ — clean`
          : dropped ? `/${pair.ref}/ — dropped`
          : extra ? `/${pair.user}/ — extra sound`
          : `you said /${pair.user}/, target /${pair.ref}/`
      }
      style={{
        fontFamily: 'var(--font-mono)',
        fontSize: '0.95rem',
        padding: '0.15rem 0.4rem',
        borderRadius: '6px',
        color,
        background: ok ? 'rgba(52,199,89,0.10)' : extra ? 'rgba(212,175,55,0.12)' : 'rgba(255,59,48,0.12)',
        border: `1px solid ${color}`,
        textDecoration: dropped ? 'line-through' : 'none',
        opacity: dropped ? 0.7 : 1,
      }}
    >
      {label || '·'}
      {wrong && (
        <span style={{ marginLeft: '0.25rem', fontSize: '0.7rem', opacity: 0.85 }}>
          ←{pair.user}
        </span>
      )}
    </span>
  )
}

export default function SentenceScore({ sentence = '', wordScores = [], score = 0, onReplay, onReference }) {
  const tokens = useMemo(() => tokenize(sentence), [sentence])
  const greekCount = tokens.filter((t) => t.greek).length
  // Only attribute per-word colors when the split lines up cleanly with the
  // sentence; otherwise the backend fell back to a whole-phrase bucket.
  const perWord = wordScores.length > 1 && wordScores.length === greekCount

  // Auto-focus the weakest word so the fix-it breakdown is visible immediately.
  const weakestIdx = useMemo(() => {
    if (!wordScores.length) return -1
    let idx = 0
    wordScores.forEach((w, i) => { if (w.score < wordScores[idx].score) idx = i })
    return wordScores[idx].score >= 85 ? -1 : idx
  }, [wordScores])

  const [selected, setSelected] = useState(weakestIdx)
  useEffect(() => { setSelected(weakestIdx) }, [weakestIdx])

  const overallStatus = statusFor(score)
  const gradeColor = COLORS[overallStatus]

  // Walk tokens, handing each Greek token the next wordScore in order.
  let gi = -1
  const active = selected >= 0 ? wordScores[selected] : null

  return (
    <div className="card card-gold" role="status" aria-live="polite" style={{ padding: '1.5rem 1.25rem' }}>
      {/* GRADE banner */}
      <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
        <span style={{ fontFamily: 'var(--font-heading)', fontSize: '0.7rem', letterSpacing: '0.18em', textTransform: 'uppercase', color: 'var(--text-muted)' }}>
          Grade
        </span>
        <span style={{ fontFamily: 'var(--font-display)', fontSize: '2.2rem', lineHeight: 1, fontWeight: 700, color: gradeColor }}>
          {Number(score).toFixed(1)}%
        </span>
      </div>

      {/* Sentence with per-word color highlight */}
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0.15rem 0.35rem', fontFamily: 'var(--font-display)', fontSize: '1.6rem', lineHeight: 1.5, marginBottom: active ? '1.1rem' : 0 }}>
        {tokens.map((tok, i) => {
          if (!tok.greek) {
            return <span key={i} style={{ color: 'var(--text-secondary)', whiteSpace: 'pre-wrap' }}>{tok.t}</span>
          }
          gi += 1
          const ws = perWord ? wordScores[gi] : null
          const st = ws ? ws.status : overallStatus
          const color = COLORS[st] || 'var(--text-primary)'
          const isSel = perWord && selected === gi
          return (
            <button
              key={i}
              onClick={() => perWord && setSelected(isSel ? -1 : gi)}
              disabled={!perWord}
              title={ws ? `${Math.round(ws.score)}%` : undefined}
              style={{
                background: isSel ? 'var(--bg-overlay)' : 'transparent',
                border: 'none',
                borderBottom: `3px solid ${color}`,
                borderRadius: '6px 6px 0 0',
                color,
                font: 'inherit',
                padding: '0 0.2rem 0.1rem',
                cursor: perWord ? 'pointer' : 'default',
              }}
            >
              {tok.t}
            </button>
          )
        })}
      </div>

      {/* Fix-it breakdown for the focused word */}
      {active && (
        <div style={{ borderTop: '1px solid var(--hairline)', paddingTop: '0.9rem' }}>
          <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', marginBottom: '0.6rem' }}>
            <span style={{ fontFamily: 'var(--font-display)', fontSize: '1.15rem', color: COLORS[active.status] }}>
              {active.text}
            </span>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: COLORS[active.status] }}>
              {Math.round(active.score)}%
            </span>
          </div>

          {active.syllables?.length > 0 ? (
            // Syllable chunks — each boxed and tinted by its own score, with the
            // exact sounds inside coloured. This is the "weather → W.EH·TH.ER".
            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'flex-end', gap: '0.5rem', marginBottom: active.issues?.length ? '0.7rem' : 0 }}>
              {active.syllables.map((syl, si) => (
                <div key={si} style={{
                  display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.25rem',
                  padding: '0.4rem 0.45rem', borderRadius: '8px',
                  border: `1px solid ${COLORS[syl.status] || 'var(--hairline)'}`,
                  background: syl.status === 'good' ? 'rgba(52,199,89,0.06)' : syl.status === 'warn' ? 'rgba(212,175,55,0.07)' : 'rgba(255,59,48,0.07)',
                }}>
                  <div style={{ display: 'flex', gap: '0.2rem' }}>
                    {syl.phonemes.map((p, i) => <SoundToken key={i} pair={p} />)}
                  </div>
                  <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.58rem', color: COLORS[syl.status] || 'var(--text-muted)', letterSpacing: '0.05em' }}>
                    {Math.round(syl.score)}%
                  </div>
                </div>
              ))}
            </div>
          ) : active.phonemes?.length > 0 ? (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.3rem', marginBottom: active.issues?.length ? '0.7rem' : 0 }}>
              {active.phonemes.map((p, i) => <SoundToken key={i} pair={p} />)}
            </div>
          ) : null}

          {active.issues?.length > 0 ? (
            <ul style={{ margin: 0, paddingLeft: '1.1rem', display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
              {active.issues.map((p, i) => (
                <li key={i} style={{ fontFamily: 'var(--font-body)', fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                  {p.detail}
                </li>
              ))}
            </ul>
          ) : (
            <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.82rem', color: 'var(--success)' }}>
              Clean — every sound in this word matched the target. ✓
            </div>
          )}

          {(onReplay || onReference) && (
            <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.8rem' }}>
              {onReplay && (
                <button className="btn btn-ghost btn-sm" onClick={onReplay}>🔊 You</button>
              )}
              {onReference && (
                <button className="btn btn-ghost btn-sm" onClick={onReference}>✅ Coach</button>
              )}
            </div>
          )}
        </div>
      )}

      {perWord && (
        <div style={{ marginTop: '0.9rem', display: 'flex', gap: '0.9rem', justifyContent: 'center', fontFamily: 'var(--font-mono)', fontSize: '0.62rem', color: 'var(--text-muted)', letterSpacing: '0.05em' }}>
          <span><span style={{ color: 'var(--success)' }}>●</span> clean</span>
          <span><span style={{ color: 'var(--gold)' }}>●</span> close</span>
          <span><span style={{ color: 'var(--error)' }}>●</span> needs work</span>
          <span style={{ fontStyle: 'italic' }}>tap a word</span>
        </div>
      )}
    </div>
  )
}
