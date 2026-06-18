import { useEffect, useMemo, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import api from '../../api'
import { useAudio } from '../../hooks/useAudio'
import { dictationCorrect } from '../../utils/score'
import PlayButton from '../kit/PlayButton'
import Ring from '../kit/Ring'
import Waveform from '../kit/Waveform'
import { prefetchGreekReference } from '../../utils/speech'

const hasGreek = (s) => /[Ͱ-Ͽ]/.test(String(s || ''))
const TEACH = new Set(['learn', 'story'])
const SPEAK = new Set(['speak', 'repeat', 'shadow'])

/**
 * Generic lesson runner. Accepts either a `loadExercises` async loader
 * (Learn Path nodes) or a ready `exercises` array (quick session). Renders every
 * exercise shape the backend produces and reports score + word_results + report.
 */
export default function LessonRunner({ exercises: given, loadExercises, onComplete, completing }) {
  const [data, setData] = useState(given ? { exercises: given } : null)
  const [err, setErr] = useState('')
  const [i, setI] = useState(0)
  const [results, setResults] = useState([])   // { type, greek, score, dim }
  const [attempts, setAttempts] = useState([])  // per-exercise evidence for the backend
  const [finished, setFinished] = useState(false)

  useEffect(() => {
    let alive = true
    if (given) { setData({ exercises: given }); return }
    if (loadExercises) {
      loadExercises()
        .then((d) => { if (alive) setData(d && d.exercises ? d : { exercises: Array.isArray(d) ? d : [] }) })
        .catch((e) => { if (alive) setErr(e?.message || 'Could not load this lesson.') })
    }
    return () => { alive = false }
  }, [loadExercises, given])

  const exercises = data?.exercises || []
  const total = exercises.length
  const ex = exercises[i]

  const record = (score, ex, detail = {}) => {
    setResults((r) => [...r, {
      type: ex.type,
      greek: ex.greek || '',
      score,
      dim: ex.mastery_dimension || null,
      counts: ex.counts_for_mastery !== false,
    }])
    // Per-exercise evidence the backend re-grades authoritatively.
    setAttempts((a) => [...a, {
      index: i,
      type: ex.type,
      greek: ex.greek || '',
      user_answer: detail.userAnswer != null ? String(detail.userAnswer) : '',
      score,
      correct: !!detail.correct,
    }])
  }

  const advance = () => {
    if (i + 1 >= total) finalize()
    else setI(i + 1)
  }

  const finalize = () => setFinished(true)

  const summary = useMemo(() => {
    const scored = results.filter((r) => r.counts && typeof r.score === 'number')
    const overall = scored.length ? Math.round(scored.reduce((a, b) => a + b.score, 0) / scored.length) : 100
    const correct = scored.filter((r) => r.score >= 85).length
    const weakWords = scored.filter((r) => r.score < 60 && r.greek).map((r) => r.greek)
    const dims = {}
    for (const r of scored) {
      if (!r.dim) continue
      dims[r.dim] = dims[r.dim] || { _s: 0, _n: 0 }
      dims[r.dim]._s += r.score; dims[r.dim]._n += 1
    }
    const dimensions = {}
    for (const [k, v] of Object.entries(dims)) dimensions[k] = { score: Math.round(v._s / v._n) }
    const wordResults = scored.filter((r) => r.greek).map((r) => ({ greek: r.greek, score: r.score }))
    return { overall, correct, total: scored.length, weakWords, dimensions, wordResults }
  }, [results])

  // Warm the reference clip for the current (and next) exercise so "Hear it"
  // plays the real Greek voice instantly instead of going cold → slow synth →
  // browser-voice fallback. Prefetch is fire-and-forget; failures are ignored.
  useEffect(() => {
    for (const j of [i, i + 1]) {
      const g = exercises[j]?.greek
      if (g && hasGreek(g)) prefetchGreekReference(g, { purpose: 'reference' })
    }
  }, [i, exercises])

  useEffect(() => {
    if (finished && onComplete) {
      onComplete(summary.overall, summary.wordResults, {
        correct: summary.correct, total: summary.total,
        weakWords: summary.weakWords, dimensions: summary.dimensions,
      }, attempts)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [finished])

  if (err) return <div className="empty"><div className="big">⚠</div>{err}</div>
  if (!data) return <div className="spinner" />
  if (total === 0) return <div className="empty"><div className="big">∅</div>This lesson has no exercises yet.</div>

  if (finished) {
    const s = summary.overall
    const tone = s >= 85 ? 'Άριστα' : s >= 60 ? 'Καλά' : 'Συνέχισε'
    return (
      <div className="rise" style={{ textAlign: 'center', padding: '1rem 0' }}>
        <Ring value={s} size={132} stroke={11}>
          <div><div className="ring-num">{s}%</div></div>
        </Ring>
        <h2 className="greek" style={{ fontSize: '2rem', marginTop: '1rem' }}>{tone}!</h2>
        <p className="muted" style={{ marginTop: 4 }}>
          {summary.correct}/{summary.total} checks solid
          {summary.weakWords.length ? ` · ${summary.weakWords.length} to revisit` : ''}
        </p>
        {completing && <div className="spinner" style={{ width: 22, height: 22, margin: '1rem auto' }} />}
      </div>
    )
  }

  return (
    <div>
      <div className="pips">
        {exercises.map((_, idx) => (
          <span key={idx} className={`pip${idx < i ? ' done' : idx === i ? ' now' : ''}`} />
        ))}
      </div>
      <motion.div key={i} initial={{ opacity: 0, x: 14 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.18 }}>
        <Step ex={ex} onDone={(score, detail) => { record(score, ex, detail); advance() }} />
      </motion.div>
    </div>
  )
}

/* ---- a single exercise step ------------------------------------------------ */
function Step({ ex, onDone }) {
  if (!ex) return null
  if (TEACH.has(ex.type)) return <Teach ex={ex} onDone={onDone} />
  if (ex.type === 'match_pairs') return <MatchPairs ex={ex} onDone={onDone} />
  if (ex.type === 'dictation') return <Dictation ex={ex} onDone={onDone} />
  if (SPEAK.has(ex.type)) return <Speak ex={ex} onDone={onDone} />
  if (ex.type === 'recall') return <Recall ex={ex} onDone={onDone} />
  if (Array.isArray(ex.choices) && ex.choices.length) return <Choice ex={ex} onDone={onDone} />
  return <Teach ex={ex} onDone={onDone} />
}

function Stem({ ex }) {
  const stem = ex.prompt || ex.question || ex.greek || ''
  return (
    <div style={{ textAlign: 'center' }}>
      {ex.image && <div style={{ fontSize: '3.4rem', lineHeight: 1 }}>{ex.image}</div>}
      <div className={hasGreek(stem) ? 'prompt-lg' : 'headline'} style={{ marginTop: ex.image ? 8 : 0 }}>{stem}</div>
      {ex.prompt_en && <div className="muted" style={{ marginTop: 6 }}>{ex.prompt_en}</div>}
      {ex.ipa && <div className="ipa" style={{ marginTop: 6 }}>/{ex.ipa}/</div>}
      {ex.audio && ex.greek && (
        <div style={{ marginTop: 12 }}>
          <PlayButton text={ex.greek} itemId={`stem-${ex.greek}`} label="Hear it" className="btn btn-ghost btn-sm" />
        </div>
      )}
    </div>
  )
}

function Teach({ ex, onDone }) {
  return (
    <div className="rise">
      <div style={{ textAlign: 'center' }}>
        {ex.greek && <div className="prompt-lg">{ex.greek}</div>}
        {ex.english && <div className="headline" style={{ color: 'var(--ink-2)', marginTop: 8, fontFamily: 'var(--sans)', fontWeight: 600, fontSize: '1.1rem' }}>{ex.english}</div>}
        {ex.ipa && <div className="ipa" style={{ marginTop: 6 }}>/{ex.ipa}/</div>}
        {ex.greek && (
          <div style={{ marginTop: 14 }}>
            <PlayButton text={ex.greek} itemId={`teach-${ex.greek}`} label="Hear it" className="btn btn-gold btn-sm" />
          </div>
        )}
      </div>
      {(ex.example_el || ex.feedback) && (
        <div className="card" style={{ marginTop: 18, background: 'var(--card-2)' }}>
          {ex.example_el && <div className="greek" style={{ fontSize: '1.15rem' }}>{ex.example_el}</div>}
          {ex.example_en && <div className="muted" style={{ marginTop: 4 }}>{ex.example_en}</div>}
          {ex.feedback && <div style={{ marginTop: ex.example_el ? 8 : 0 }}>{ex.feedback}</div>}
        </div>
      )}
      <button className="btn btn-primary btn-lg btn-block" style={{ marginTop: 20 }} onClick={() => onDone(100, { correct: true })}>Got it →</button>
    </div>
  )
}

function Choice({ ex, onDone }) {
  const [picked, setPicked] = useState(null)
  const answer = ex.answer
  const choose = (c) => {
    if (picked != null) return
    setPicked(c)
    const correct = String(c) === String(answer)
    setTimeout(() => onDone(correct ? 100 : 0, { userAnswer: c, correct }), 850)
  }
  return (
    <div>
      <Stem ex={ex} />
      <div className="choices">
        {ex.choices.map((c, idx) => {
          let cls = 'choice'
          if (picked != null) {
            if (String(c) === String(answer)) cls += ' correct'
            else if (String(c) === String(picked)) cls += ' wrong'
          }
          return (
            <button key={idx} className={cls} disabled={picked != null} onClick={() => choose(c)}>
              <span className="lead">{String.fromCharCode(65 + idx)}</span>
              <span className={hasGreek(c) ? 'greek' : undefined} style={hasGreek(c) ? { fontSize: '1.2rem' } : undefined}>{c}</span>
            </button>
          )
        })}
      </div>
      {picked != null && (
        <div className={`feedback-line ${String(picked) === String(answer) ? 'ok' : 'no'}`}>
          {String(picked) === String(answer)
            ? (ex.feedback || 'Σωστά! Correct.')
            : <>Not quite — it’s <b>{answer}</b>.</>}
        </div>
      )}
    </div>
  )
}

function Dictation({ ex, onDone }) {
  const [val, setVal] = useState('')
  const [done, setDone] = useState(null)
  const check = () => {
    if (done != null) return
    const ok = dictationCorrect(val, ex.answer, ex.variants)
    setDone(ok)
    setTimeout(() => onDone(ok ? 100 : 0, { userAnswer: val, correct: ok }), 1100)
  }
  return (
    <div>
      <div style={{ textAlign: 'center' }}>
        <div className="eyebrow">Listen & type</div>
        <div style={{ marginTop: 10 }}>
          <PlayButton text={ex.greek || ex.answer} itemId={`dict-${ex.greek}`} label="Play audio" className="btn btn-gold" />
        </div>
        {ex.english && <div className="muted" style={{ marginTop: 8 }}>“{ex.english}”</div>}
      </div>
      <input
        className="input greek" style={{ marginTop: 18, width: '100%', fontSize: '1.3rem', textAlign: 'center' }}
        value={val} onChange={(e) => setVal(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && check()}
        placeholder="Type what you hear…" autoFocus disabled={done != null}
      />
      {done == null
        ? <button className="btn btn-primary btn-block" style={{ marginTop: 16 }} disabled={!val.trim()} onClick={check}>Check</button>
        : <div className={`feedback-line ${done ? 'ok' : 'no'}`}>{done ? 'Σωστά!' : <>The answer is <b className="greek">{ex.answer}</b></>}</div>}
    </div>
  )
}

function Recall({ ex, onDone }) {
  const [revealed, setRevealed] = useState(false)
  return (
    <div style={{ textAlign: 'center' }}>
      <div className="eyebrow">Recall</div>
      <div className="prompt-lg" style={{ marginTop: 12 }}>{ex.prompt || ex.english}</div>
      {!revealed
        ? <button className="btn btn-ghost btn-lg" style={{ marginTop: 20 }} onClick={() => setRevealed(true)}>Reveal answer</button>
        : (
          <>
            <div className="greek" style={{ fontSize: '2rem', marginTop: 16 }}>{ex.answer || ex.greek}</div>
            {ex.greek && <div style={{ marginTop: 10 }}><PlayButton text={ex.greek} itemId={`rec-${ex.greek}`} label="Hear it" className="btn btn-ghost btn-sm" /></div>}
            <div className="row" style={{ justifyContent: 'center', marginTop: 20, gap: '0.7rem' }}>
              <button className="btn btn-ghost" onClick={() => onDone(40, { correct: false })}>Not yet</button>
              <button className="btn btn-primary" onClick={() => onDone(100, { correct: true })}>I knew it</button>
            </div>
          </>
        )}
    </div>
  )
}

function Speak({ ex, onDone }) {
  const { isRecording, waveformData, startRecording, stopRecording, permissionDenied } = useAudio()
  const [score, setScore] = useState(null)
  const [busy, setBusy] = useState(false)
  const [heard, setHeard] = useState('')
  const coached = ex.coached === true || ex.counts_for_mastery === false
  const startedRef = useRef(false)

  const toggle = async () => {
    if (isRecording) {
      const blob = await stopRecording()
      if (!blob) return
      setBusy(true)
      try {
        const res = await api.analyzePronunciation(blob, ex.greek, ex.ipa || '', 'learn-path')
        setScore(Math.round(res.score || 0))
        setHeard(res.heard || '')
      } catch {
        setScore(coached ? 80 : 60)
      } finally {
        setBusy(false)
      }
    } else {
      startedRef.current = true
      startRecording()
    }
  }

  return (
    <div style={{ textAlign: 'center' }}>
      <div className="eyebrow">{coached ? 'Say it — coached, no pressure' : 'Say it'}</div>
      <div className="prompt-lg" style={{ marginTop: 12 }}>{ex.greek}</div>
      {ex.english && <div className="muted" style={{ marginTop: 4 }}>{ex.english}</div>}
      {ex.ipa && <div className="ipa" style={{ marginTop: 4 }}>/{ex.ipa}/</div>}
      <div style={{ margin: '14px 0 6px' }}>
        <PlayButton text={ex.greek} itemId={`sp-${ex.greek}`} label="Hear model" className="btn btn-ghost btn-sm" />
      </div>

      {isRecording && <div style={{ margin: '10px 0' }}><Waveform data={waveformData} /></div>}

      {permissionDenied && <div className="feedback-line no">Microphone access was blocked — allow it to practise speaking.</div>}

      {score == null ? (
        <button className="mic-btn" style={{ marginTop: 8 }} onClick={toggle} disabled={busy}>
          {busy ? '…' : isRecording ? '■' : '🎙'}
        </button>
      ) : (
        <div className="rise">
          <Ring value={score} size={96} stroke={9}><div className="ring-num">{score}</div></Ring>
          {heard && <div className="muted" style={{ marginTop: 8 }}>Heard: <span className="greek">{heard}</span></div>}
          <div className="row" style={{ justifyContent: 'center', marginTop: 16, gap: '0.6rem' }}>
            <button className="btn btn-ghost" onClick={() => { setScore(null); setHeard('') }}>Try again</button>
            <button className="btn btn-primary" onClick={() => onDone(coached ? Math.max(score, 80) : score, { userAnswer: heard, correct: score >= 80 })}>Continue →</button>
          </div>
        </div>
      )}
      {isRecording && <div className="muted" style={{ marginTop: 10 }}>Tap ■ when you’re done</div>}
    </div>
  )
}

function MatchPairs({ ex, onDone }) {
  const pairs = ex.pairs || []
  const greeks = useMemo(() => pairs.map((p, i) => ({ ...p, id: i })), [pairs])
  const englishes = useMemo(() => [...greeks].sort(() => Math.random() - 0.5), [greeks])
  const [selG, setSelG] = useState(null)
  const [selE, setSelE] = useState(null)
  const [matched, setMatched] = useState({})
  const [wrong, setWrong] = useState(0)

  useEffect(() => {
    if (selG != null && selE != null) {
      if (selG === selE) setMatched((m) => ({ ...m, [selG]: true }))
      else setWrong((w) => w + 1)
      const t = setTimeout(() => { setSelG(null); setSelE(null) }, 350)
      return () => clearTimeout(t)
    }
  }, [selG, selE])

  const allDone = Object.keys(matched).length === greeks.length && greeks.length > 0

  return (
    <div>
      <div style={{ textAlign: 'center' }} className="eyebrow">{ex.prompt || 'Match the pairs'}</div>
      <div className="pairs">
        <div className="stack" style={{ gap: '0.6rem' }}>
          {greeks.map((p) => (
            <button key={`g${p.id}`} className={`pair-btn greek${matched[p.id] ? ' matched' : ''}${selG === p.id ? ' sel' : ''}`}
              disabled={matched[p.id]} onClick={() => setSelG(p.id)}>{p.greek}</button>
          ))}
        </div>
        <div className="stack" style={{ gap: '0.6rem' }}>
          {englishes.map((p) => (
            <button key={`e${p.id}`} className={`pair-btn${matched[p.id] ? ' matched' : ''}${selE === p.id ? ' sel' : ''}`}
              disabled={matched[p.id]} onClick={() => setSelE(p.id)}>{p.english}</button>
          ))}
        </div>
      </div>
      {allDone && (
        <button className="btn btn-primary btn-block" style={{ marginTop: 18 }}
          onClick={() => onDone(wrong === 0 ? 100 : Math.max(50, 100 - wrong * 15), { correct: wrong === 0 })}>
          Continue →
        </button>
      )}
    </div>
  )
}
