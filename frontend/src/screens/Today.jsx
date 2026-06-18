import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import Ring from '../components/kit/Ring'
import LessonRunner from '../components/learn/LessonRunner'

function greetingWord() {
  const h = new Date().getHours()
  if (h >= 5 && h < 12) return { el: 'Καλημέρα', en: 'Good morning' }
  if (h >= 12 && h < 19) return { el: 'Καλησπέρα', en: 'Good afternoon' }
  if (h >= 19 && h < 23) return { el: 'Καλησπέρα', en: 'Good evening' }
  return { el: 'Γειά σου', en: 'Hello' }
}

// Backend reason/nudge fields may be a plain string OR a structured
// { primary, secondary, evidence } object. Rendering the raw object as a React
// child throws ("Objects are not valid as a React child") and blanks the app,
// so always coerce to a readable string before rendering.
function reasonText(v) {
  if (!v) return ''
  if (typeof v === 'string') return v
  if (typeof v === 'object') return v.primary || v.secondary || v.text || ''
  return String(v)
}

export default function Today() {
  const [home, setHome] = useState(null)
  const [greet, setGreet] = useState(null)
  const [answer, setAnswer] = useState('')
  const [answered, setAnswered] = useState(false)
  const [quick, setQuick] = useState(null)        // { exercises, concept_tag, section_key }
  const [quickDone, setQuickDone] = useState(false)
  const [toast, setToast] = useState('')

  const loadHome = () => api.home().then(setHome).catch(() => setHome({ status: 'error' }))

  useEffect(() => {
    loadHome()
    api.homeGreeting().then(setGreet).catch(() => {})
  }, [])

  const sendAnswer = () => {
    if (!greet?.id || !answer.trim()) return
    setAnswered(true)
    api.answerHome(greet.id, answer.trim()).catch(() => {})
  }

  const startQuick = async () => {
    const qp = home?.quick_pick || {}
    try {
      const res = await api.quickStart({ concept_tag: qp.concept_tag, section_key: qp.section_key })
      setQuick({ exercises: res.exercises || [], concept_tag: res.concept_tag, section_key: res.section_key })
      setQuickDone(false)
    } catch {
      setToast('Could not start the quick session.')
    }
  }

  const finishQuick = async (score, wordResults) => {
    setQuickDone(true)
    try {
      await api.quickComplete({
        score, word_results: wordResults || [],
        concept_tag: quick?.concept_tag, section_key: quick?.section_key,
      })
      setToast(`Quick session done · ${Math.round(score)}%`)
      loadHome()
    } catch { /* keep */ }
    setTimeout(() => setQuick(null), 1400)
  }

  if (!home) return <div className="spinner" />

  const gw = greetingWord()
  const ret = home.retention || {}
  const rec = home.recommended_practice || {}
  const qp = home.quick_pick || {}
  const plan = home.daily_plan || {}
  const weak = home.weak_concepts || []
  const due = home.review_due || []
  const wins = home.recent_wins || []
  const readiness = Math.round(home.graduation?.overall_readiness ?? home.overall_progress ?? 0)
  const pool = ret.pool || {}
  const poolNow = pool.accumulated ?? pool.mastered ?? pool.count ?? pool.examples ?? null
  const poolTarget = pool.required_examples ?? pool.target ?? pool.required ?? pool.goal ?? null
  const planSteps = plan.steps || plan.items || []

  return (
    <div>
      {/* hero */}
      <section className="hero rise">
        <div className="hero-grid">
          <div>
            <div className="eyebrow">{new Date().toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' })}</div>
            <h1 className="hello" style={{ marginTop: 8 }}>
              {gw.el}<span className="accent">.</span>
            </h1>
            <p className="muted" style={{ marginTop: 10, fontSize: '1.05rem', maxWidth: '46ch' }}>
              {reasonText(ret.nudge) || `You’re building ${home.level || 'A1'} Greek. ${rec.title ? `Next up: ${String(rec.title).toLowerCase()}.` : 'Pick up where you left off.'}`}
            </p>
            <div className="row wrap" style={{ marginTop: 18 }}>
              <Link to={rec.route && rec.route !== '/tutor' ? rec.route : '/learn'} className="btn btn-primary btn-lg">
                ❖ {rec.title || 'Continue your journey'}
              </Link>
              <button className="btn btn-ghost btn-lg" onClick={startQuick}>
                ⚡ {qp.title || '2-minute warm-up'}
              </button>
            </div>
          </div>

          <div className="stack" style={{ gap: '0.9rem' }}>
            <div className="streak">
              <div className="flame" aria-hidden="true">🔥</div>
              <div>
                <div className="n tnum">{ret.streak ?? 0}</div>
                <div className="muted" style={{ fontSize: '0.82rem' }}>day streak · {ret.daily_goal_label || 'daily goal'}</div>
              </div>
              <div style={{ marginLeft: 'auto', textAlign: 'right' }}>
                <Ring value={ret.goal_met_today ? 100 : 35} size={52} stroke={6}>
                  <span style={{ fontSize: '0.7rem' }} aria-hidden="true">{ret.goal_met_today ? '✓' : '◔'}</span>
                </Ring>
              </div>
            </div>

            {/* greeting / talking avatar */}
            {greet && (
              <div className="card">
                <div className="greet">
                  <div className="avatar" aria-hidden="true">Ε</div>
                  <div style={{ flex: 1 }}>
                    <div className="card-eyebrow" style={{ marginBottom: 4 }}>Ελένη asks</div>
                    <div className="greet-q greek">{greet.question}</div>
                    {greet.question_en && <div className="muted" style={{ fontSize: '0.82rem', marginTop: 2 }}>{greet.question_en}</div>}
                    {!answered ? (
                      <div className="field">
                        <input value={answer} onChange={(e) => setAnswer(e.target.value)}
                          onKeyDown={(e) => e.key === 'Enter' && sendAnswer()} placeholder="Reply in Greek or English…" />
                        <button className="btn btn-sm btn-ink" onClick={sendAnswer} disabled={!answer.trim()}>Send</button>
                      </div>
                    ) : (
                      <div className="feedback-line ok" style={{ marginTop: 8 }}>Ωραία! Saved — μπράβο.</div>
                    )}
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* stat tiles */}
      <div className="tiles">
        <div className="tile rise" style={{ animationDelay: '40ms' }}>
          <div className="k">Readiness · {home.level || 'A1'}</div>
          <div className="row" style={{ marginTop: 6 }}>
            <Ring value={readiness} size={48} stroke={6}><span style={{ fontSize: '0.62rem' }} className="tnum">{readiness}</span></Ring>
            <div className="v tnum" style={{ fontSize: '1.5rem' }}>{readiness}<small>%</small></div>
          </div>
        </div>
        <div className="tile rise" style={{ animationDelay: '90ms' }}>
          <div className="k">Reviews due</div>
          <div className="v tnum">{home.due_count ?? due.length}</div>
        </div>
        <div className="tile rise" style={{ animationDelay: '140ms' }}>
          <div className="k">Longest streak</div>
          <div className="v tnum">{ret.longest_streak ?? ret.streak ?? 0}<small> days</small></div>
        </div>
        <div className="tile rise" style={{ animationDelay: '190ms' }}>
          <div className="k">Mastery pool</div>
          <div className="v tnum">{poolNow != null ? poolNow : weak.length}{poolTarget != null && <small> / {poolTarget}</small>}</div>
        </div>
      </div>

      {/* two columns */}
      <div className="grid cols-2">
        <div className="stack" style={{ gap: '1.1rem' }}>
          <div className="card raise">
            <div className="card-eyebrow">Today’s focus</div>
            <h3 className="headline" style={{ fontSize: '1.4rem' }}>{rec.title || 'Start your A1 foundation'}</h3>
            <p className="muted" style={{ marginTop: 6 }}>{reasonText(rec.reason) || reasonText(qp.reason)}</p>
            {planSteps.length > 0 && (
              <div style={{ marginTop: 12 }}>
                {planSteps.slice(0, 4).map((it, idx) => (
                  <div className="lrow" key={idx}>
                    <span className="lead">{idx + 1}</span>
                    <span style={{ flex: 1 }}>{it.title || it.label || it.concept_title || (typeof it === 'string' ? it : 'Practice item')}</span>
                    {it.section_key && <span className="chip">{it.section_key}</span>}
                  </div>
                ))}
              </div>
            )}
            <div className="row wrap" style={{ marginTop: 14 }}>
              <Link to="/learn" className="btn btn-primary btn-sm">Open journey →</Link>
              <button className="btn btn-ghost btn-sm" onClick={startQuick}>Quick warm-up</button>
            </div>
          </div>

          {wins.length > 0 && (
            <div className="card">
              <div className="card-eyebrow">Recent wins</div>
              {wins.slice(0, 4).map((w, idx) => (
                <div className="lrow" key={idx}>
                  <span className="lead">✦</span>
                  <span style={{ flex: 1 }}>{w}</span>
                  <span className="pillbadge win">win</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="stack" style={{ gap: '1.1rem' }}>
          <div className="card">
            <div className="spread">
              <div className="card-eyebrow" style={{ margin: 0 }}>Needs attention</div>
              <Link to="/analytics" className="chip">All progress →</Link>
            </div>
            {weak.length === 0 && due.length === 0 && (
              <div className="empty" style={{ padding: '1.4rem' }}><div className="big">✓</div>Nothing shaky right now — keep the streak alive.</div>
            )}
            {due.slice(0, 4).map((c, idx) => (
              <div className="lrow" key={`d${idx}`}>
                <span className="lead">◷</span>
                <span style={{ flex: 1 }}>{c.title || c.concept_title || c.concept_tag}</span>
                <span className="pillbadge due">due</span>
              </div>
            ))}
            {weak.slice(0, 4).map((c, idx) => (
              <div className="lrow" key={`w${idx}`}>
                <span className="lead">△</span>
                <span style={{ flex: 1 }}>{c.title || c.concept_title || c.concept_tag}</span>
                <span className="pillbadge weak">weak</span>
              </div>
            ))}
          </div>

          <div className="card" style={{ background: 'linear-gradient(160deg, var(--card), var(--card-2))' }}>
            <div className="card-eyebrow">Keep the flame</div>
            <p style={{ marginTop: 2 }}>
              {ret.next_milestone ? <>Next milestone at <b className="tnum">{ret.next_milestone}</b> days.</> : 'Practise a little every day.'}
              {ret.freezes_available ? <> You hold <b className="tnum">{ret.freezes_available}</b> streak freeze{ret.freezes_available > 1 ? 's' : ''}.</> : ''}
            </p>
            <div className="meander" style={{ marginTop: 14 }} />
          </div>
        </div>
      </div>

      {/* quick session overlay */}
      <AnimatePresence>
        {quick && (
          <motion.div className="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onMouseDown={(e) => { if (e.target === e.currentTarget && quickDone) setQuick(null) }}>
            <motion.div className="sheet" initial={{ y: 16, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 12, opacity: 0 }}
              transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}>
              <div className="sheet-head">
                <div>
                  <div className="card-eyebrow" style={{ margin: 0 }}>Quick session · ~2 min</div>
                  <h2 className="headline" style={{ fontSize: '1.5rem' }}>{qp.title || 'Warm-up'}</h2>
                </div>
                <button className="btn btn-ghost btn-sm" onClick={() => setQuick(null)}>✕</button>
              </div>
              <div className="meander" style={{ margin: '0 0 1rem' }} />
              <LessonRunner exercises={quick.exercises} completing={quickDone} onComplete={finishQuick} />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {toast && <Toast msg={toast} onDone={() => setToast('')} />}
      </AnimatePresence>
    </div>
  )
}

function Toast({ msg, onDone }) {
  useEffect(() => { const t = setTimeout(onDone, 2600); return () => clearTimeout(t) }, [onDone])
  return (
    <motion.div className="toast" initial={{ y: 30, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 20, opacity: 0 }}>
      <span className="ic" aria-hidden="true">✦</span>{msg}
    </motion.div>
  )
}
