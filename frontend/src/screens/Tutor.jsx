import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import LessonRunner from '../components/learn/LessonRunner'
import PlayButton from '../components/kit/PlayButton'

const SKILLS = ['mixed', 'vocabulary', 'grammar', 'pronunciation', 'conversation']
const DIFFS = ['beginner', 'intermediate', 'advanced']
const hasGreek = (s) => /[Ͱ-Ͽ]/.test(String(s || ''))

function runnableExercises(lesson) {
  const arr = lesson?.exercises || lesson?.items || lesson?.steps
  if (Array.isArray(arr) && arr.some((x) => x && x.type)) return arr.filter((x) => x && x.type)
  return null
}

export default function Tutor() {
  const [ctx, setCtx] = useState(null)
  const [request, setRequest] = useState('')
  const [skill, setSkill] = useState('mixed')
  const [diff, setDiff] = useState('beginner')
  const [minutes, setMinutes] = useState(15)
  const [generating, setGenerating] = useState(false)
  const [result, setResult] = useState(null)   // { lesson, practice }
  const [runner, setRunner] = useState(null)
  const [completing, setCompleting] = useState(false)

  const loadCtx = () => api.tutorContext().then(setCtx).catch(() => setCtx({}))
  useEffect(() => { loadCtx() }, [])

  const generate = async () => {
    setGenerating(true); setResult(null)
    try {
      const res = await api.generatePractice({ request: request.trim(), category: 'mixed', skill, difficulty: diff, minutes: Number(minutes), save: true })
      setResult(res); loadCtx()
    } catch { /* noop */ } finally { setGenerating(false) }
  }

  const complete = async (score, wr, report) => {
    setCompleting(true)
    try {
      if (result?.practice?.id) await api.completeGeneratedPractice(result.practice.id)
    } catch { /* noop */ } finally {
      setCompleting(false)
      setTimeout(() => { setRunner(null); loadCtx() }, 1100)
    }
  }

  const lesson = result?.lesson
  const runnable = runnableExercises(lesson)
  const practices = ctx?.generated_practices || []

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">AI Tutor · Δάσκαλος</div>
          <h1>Ask for a <span style={{ color: 'var(--terra)' }}>lesson</span></h1>
          <p className="sub">Describe what you want to work on and the tutor builds a focused practice set from your weak words and curriculum.</p>
        </div>
      </div>

      <div className="card pad-lg" style={{ marginBottom: '1.2rem' }}>
        <textarea className="input" style={{ width: '100%', minHeight: 90, resize: 'vertical' }}
          placeholder="e.g. I keep mixing up the accusative when ordering food — drill that with me."
          value={request} onChange={(e) => setRequest(e.target.value)} />
        <div className="row wrap" style={{ gap: '0.6rem', marginTop: 12 }}>
          <div className="segmented">{SKILLS.map((s) => <button key={s} className={skill === s ? 'on' : ''} onClick={() => setSkill(s)}>{s}</button>)}</div>
          <div className="segmented">{DIFFS.map((d) => <button key={d} className={diff === d ? 'on' : ''} onClick={() => setDiff(d)}>{d}</button>)}</div>
          <div className="segmented">{[10, 15, 25].map((m) => <button key={m} className={minutes === m ? 'on' : ''} onClick={() => setMinutes(m)}>{m}m</button>)}</div>
          <button className="btn btn-primary" style={{ marginLeft: 'auto' }} onClick={generate} disabled={generating}>{generating ? 'Thinking…' : '✦ Build lesson'}</button>
        </div>
      </div>

      <AnimatePresence>
        {lesson && (
          <motion.div className="card raise" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} style={{ marginBottom: '1.2rem' }}>
            <div className="card-eyebrow">{lesson.skill || skill} · {lesson.difficulty || diff}</div>
            <h2 className="headline" style={{ fontSize: '1.5rem' }}>{lesson.focus || lesson.title || 'Your practice'}</h2>
            {lesson.summary && <p className="muted" style={{ marginTop: 6 }}>{lesson.summary}</p>}
            {Array.isArray(lesson.objectives) && (
              <div style={{ marginTop: 10 }}>
                {lesson.objectives.slice(0, 5).map((o, i) => <div className="lrow" key={i}><span className="lead">→</span><span>{typeof o === 'string' ? o : o.text}</span></div>)}
              </div>
            )}
            {/* readable preview of steps if not runnable */}
            {!runnable && Array.isArray(lesson.items || lesson.steps) && (
              <div style={{ marginTop: 10 }}>
                {(lesson.items || lesson.steps).slice(0, 8).map((it, i) => {
                  const gk = it.greek || it.prompt || ''
                  return (
                    <div className="lrow" key={i}>
                      <span className="lead">{i + 1}</span>
                      <span style={{ flex: 1 }} className={hasGreek(gk) ? 'greek' : ''}>{gk || it.english || JSON.stringify(it)}</span>
                      {hasGreek(gk) && <PlayButton text={gk} itemId={`tut-${i}`} label="" className="btn btn-ghost btn-sm" />}
                    </div>
                  )
                })}
              </div>
            )}
            {runnable && <button className="btn btn-primary" style={{ marginTop: 14 }} onClick={() => setRunner(runnable)}>▶ Start interactive practice</button>}
          </motion.div>
        )}
      </AnimatePresence>

      <div className="card">
        <div className="card-eyebrow">Recent practices</div>
        {practices.length === 0 && <p className="muted">Generated practices will collect here.</p>}
        {practices.slice(0, 8).map((pr) => (
          <div className="lrow" key={pr.id}>
            <span className="lead">✦</span>
            <span style={{ flex: 1 }}>{pr.lesson?.focus || pr.request || `Practice #${pr.id}`}</span>
            <span className="chip">{pr.skill || 'mixed'}</span>
            {pr.completed ? <span className="pillbadge win">done</span>
              : <button className="btn btn-ghost btn-sm" onClick={() => api.completeGeneratedPractice(pr.id).then(loadCtx)}>Mark done</button>}
          </div>
        ))}
      </div>

      <AnimatePresence>
        {runner && (
          <motion.div className="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <motion.div className="sheet" initial={{ y: 16, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 12, opacity: 0 }}>
              <div className="sheet-head">
                <div><div className="card-eyebrow" style={{ margin: 0 }}>Tutor practice</div><h2 className="headline" style={{ fontSize: '1.5rem' }}>{lesson?.focus || 'Practice'}</h2></div>
                <button className="btn btn-ghost btn-sm" onClick={() => setRunner(null)}>✕ Close</button>
              </div>
              <div className="meander" style={{ margin: '0 0 1.1rem' }} />
              <LessonRunner exercises={runner} completing={completing} onComplete={complete} />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
