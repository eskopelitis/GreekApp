import { useEffect, useMemo, useState } from 'react'
import api from '../api'
import { useApp } from '../store'
import { playGreekReference } from '../utils/speech'

const CATEGORIES = [
  { key: 'mixed', label: 'Mixed' },
  { key: 'greetings', label: 'Greetings' },
  { key: 'numbers', label: 'Numbers' },
  { key: 'food', label: 'Food' },
  { key: 'family', label: 'Family' },
  { key: 'colors', label: 'Colors' },
  { key: 'verbs', label: 'Verbs' },
  { key: 'travel', label: 'Travel' },
  { key: 'body', label: 'Body' },
  { key: 'adjectives', label: 'Adjectives' },
]

const SKILLS = [
  'mixed',
  'speaking',
  'listening',
  'pronunciation',
  'reading',
  'writing',
  'grammar',
]

const DIFFICULTIES = ['beginner', 'easy', 'medium', 'hard']

function pillText(items) {
  if (!items?.length) return 'mixed'
  return items.join(' + ')
}

function sourceLabel(source) {
  if (source === 'deepseek') return 'DeepSeek Lesson'
  if (source === 'local_lm') return 'Local LM Lesson'
  return 'Fallback Lesson'
}

export default function Tutor() {
  const { state } = useApp()
  const { backendStatus } = state
  const [request, setRequest] = useState('Practice ordering food and speaking out loud')
  const [category, setCategory] = useState('mixed')
  const [skill, setSkill] = useState('speaking')
  const [difficulty, setDifficulty] = useState('beginner')
  const [minutes, setMinutes] = useState(20)
  const [lesson, setLesson] = useState(null)
  const [practice, setPractice] = useState(null)
  const [recommendations, setRecommendations] = useState(null)
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(false)
  const [recommending, setRecommending] = useState(false)
  const [error, setError] = useState('')
  const [playing, setPlaying] = useState('')

  const piper = backendStatus?.tts?.piper
  const piperReady = piper?.available === true

  useEffect(() => {
    api.generatedPractices().then(setHistory).catch(() => {})
  }, [])

  const stats = useMemo(() => {
    const total = history.length
    const completed = history.filter(h => h.completed).length
    const lmCount = history.filter(h => h.source && h.source !== 'fallback').length
    return { total, completed, lmCount }
  }, [history])

  const generate = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await api.generatePractice({
        request,
        category,
        skill,
        difficulty,
        minutes: Number(minutes),
        save: true,
      })
      setLesson(data.lesson)
      setPractice(data.practice)
      const nextHistory = await api.generatedPractices()
      setHistory(nextHistory)
    } catch (e) {
      setError(e.message || 'Could not generate practice.')
    } finally {
      setLoading(false)
    }
  }

  const suggest = async () => {
    setRecommending(true)
    setError('')
    try {
      const data = await api.recommendNextSteps()
      setRecommendations(data)
    } catch (e) {
      setError(e.message || 'Could not get recommendations.')
    } finally {
      setRecommending(false)
    }
  }

  const openPractice = item => {
    setPractice(item)
    setLesson(item.lesson)
  }

  const markComplete = async () => {
    if (!practice?.id) return
    try {
      const updated = await api.completeGeneratedPractice(practice.id)
      setPractice(updated)
      setHistory(h => h.map(item => item.id === updated.id ? updated : item))
      try {
        const conceptTag = lesson?.target_concept_tag || `a1.lessons.${practice.category || category || 'mixed'}`
        await api.recordCurriculumAttempt({
          greek: lesson?.title || practice.title || 'Generated practice',
          english: lesson?.rationale || '',
          concept_tag: conceptTag,
          concept_title: lesson?.target_concept_title || lesson?.title || practice.title,
          level: lesson?.level || 'A1',
          section_key: conceptTag.split('.')[1] || 'lessons',
          skill_type: practice.skill || skill || 'mixed',
          user_answer: 'completed',
          correct_answer: 'completed',
          score: 88,
          ai_feedback: 'Generated lesson completed.',
          provider: lesson?.source || practice.source || 'fallback',
          mastered: true,
        })
      } catch {}
    } catch (e) {
      setError(e.message || 'Could not mark complete.')
    }
  }

  const playGreek = async text => {
    if (!text) return
    setPlaying(text)
    setError('')
    try {
      const playback = await playGreekReference(text)
      if (playback.engine === 'browser') {
        setError(`Using browser voice (${playback.voice}) because Piper is not ready yet.`)
      }
    } catch (e) {
      setError(e.message || 'Greek audio is not ready yet. Check Piper status in the sidebar or health response.')
    } finally {
      setPlaying('')
    }
  }

  return (
    <div>
      <div className="anim-fade">
        <div className="page-title">AI Tutor</div>
        <p className="page-subtitle">Generate practice units, research your progress, and turn weak spots into the next session.</p>
      </div>

      {!piperReady && (
        <div className="alert alert-warn anim-fade" style={{ marginBottom: '1rem' }}>
          <span>Voice</span>
          <span>
            Piper model found: {piper?.model_exists ? 'yes' : 'no'}.
            Config found: {piper?.config_exists ? 'yes' : 'no'}.
            Executable found: {piper?.executable ? 'yes' : 'no'}.
            Add the matching <code>el_GR-rapunzelina-low.onnx.json</code> and install the <code>piper</code> CLI for free Greek audio.
          </span>
        </div>
      )}

      {error && (
        <div className="alert alert-warn anim-fade" style={{ marginBottom: '1rem' }}>
          <span>Error</span>
          <span>{error}</span>
        </div>
      )}

      <div className="tutor-layout">
        <section className="tutor-console card card-gold anim-fade anim-delay-1">
          <div className="tutor-console-glow" />
          <div className="section-title">Generate Practice</div>
          <textarea
            className="input-field tutor-prompt"
            value={request}
            onChange={e => setRequest(e.target.value)}
            placeholder="Tell the tutor what you want to practice..."
          />

          <div className="tutor-controls">
            <label>
              <span>Category</span>
              <select className="input-field" value={category} onChange={e => setCategory(e.target.value)}>
                {CATEGORIES.map(c => <option key={c.key} value={c.key}>{c.label}</option>)}
              </select>
            </label>
            <label>
              <span>Skill</span>
              <select className="input-field" value={skill} onChange={e => setSkill(e.target.value)}>
                {SKILLS.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </label>
            <label>
              <span>Difficulty</span>
              <select className="input-field" value={difficulty} onChange={e => setDifficulty(e.target.value)}>
                {DIFFICULTIES.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
            </label>
            <label>
              <span>Minutes</span>
              <input className="input-field" type="number" min="5" max="60" value={minutes} onChange={e => setMinutes(e.target.value)} />
            </label>
          </div>

          <div className="tutor-actions">
            <button className="btn btn-primary" onClick={generate} disabled={loading}>
              {loading ? <span className="loading-spinner" /> : 'Generate Practice'}
            </button>
            <button className="btn btn-aegean" onClick={suggest} disabled={recommending}>
              {recommending ? <span className="loading-spinner" /> : 'Suggest Next Steps'}
            </button>
          </div>
        </section>

        <aside className="tutor-side anim-fade anim-delay-2">
          <div className="card">
            <div className="section-title">Practice Memory</div>
            <div className="tutor-stat-row">
              <div><strong>{stats.total}</strong><span>generated</span></div>
              <div><strong>{stats.completed}</strong><span>complete</span></div>
              <div><strong>{stats.lmCount}</strong><span>AI-made</span></div>
            </div>
          </div>

          <div className="card tutor-history">
            <div className="section-title">Saved Units</div>
            {history.length === 0 ? (
              <div className="tutor-muted">Generated lessons will appear here.</div>
            ) : history.slice(0, 8).map(item => (
              <button key={item.id} className="tutor-history-item" onClick={() => openPractice(item)}>
                <span>{item.title}</span>
                <small>{item.category} · {item.skill} · {item.completed ? 'done' : 'open'}</small>
              </button>
            ))}
          </div>
        </aside>
      </div>

      {recommendations && (
        <section className="card card-aegean tutor-recs anim-fade">
          <div className="section-title">Next-Step Research</div>
          <p>{recommendations.summary}</p>
          <div className="tutor-rec-grid">
            {recommendations.recommendations?.map((rec, i) => (
              <div key={`${rec.title}-${i}`} className="tutor-rec">
                <div className={`priority ${rec.priority}`}>{rec.priority}</div>
                <h3>{rec.title}</h3>
                <p>{rec.reason}</p>
                <small>{rec.action}</small>
              </div>
            ))}
          </div>
        </section>
      )}

      {lesson && (
        <section className="tutor-lesson anim-fade">
          <div className="tutor-lesson-header card">
            <div>
              <div className="section-title">{sourceLabel(lesson.source)}</div>
              <h2>{lesson.title}</h2>
              <p>{lesson.rationale}</p>
            </div>
            <div className="tutor-lesson-meta">
              <span>{lesson.level}</span>
              <span>{lesson.estimated_minutes} min</span>
              <span>{pillText(lesson.skills)}</span>
            </div>
          </div>

          {(lesson.new_words?.length > 0 || lesson.review_words?.length > 0) && (
            <div className="tutor-word-bank">
              {[...(lesson.review_words || []), ...(lesson.new_words || [])].slice(0, 14).map((word, i) => (
                <button key={`${word.greek}-${i}`} className="tutor-word-chip" onClick={() => playGreek(word.greek)}>
                  <span>{word.greek}</span>
                  <small>{word.english}</small>
                </button>
              ))}
            </div>
          )}

          <div className="tutor-drills">
            {lesson.drills?.map((drill, i) => (
              <div key={`${drill.title}-${i}`} className="card tutor-drill">
                <div className="tutor-drill-head">
                  <span>{String(i + 1).padStart(2, '0')}</span>
                  <div>
                    <h3>{drill.title}</h3>
                    <p>{drill.instructions}</p>
                  </div>
                </div>
                <div className="tutor-drill-items">
                  {drill.items?.map((item, idx) => (
                    <div key={`${item.greek}-${idx}`} className="tutor-drill-item">
                      <button className="btn btn-ghost btn-sm" onClick={() => playGreek(item.greek)} disabled={playing === item.greek}>
                        {playing === item.greek ? 'Playing' : 'Play'}
                      </button>
                      <div>
                        <strong>{item.greek || item.prompt}</strong>
                        <span>{item.english || item.answer}</span>
                        {item.ipa && <small>/{item.ipa}/</small>}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>

          <div className="card card-success tutor-complete">
            <div>
              <div className="section-title">Success Criteria</div>
              <ul>
                {lesson.success_criteria?.map((item, i) => <li key={i}>{item}</li>)}
              </ul>
              {lesson.tutor_notes && <p>{lesson.tutor_notes}</p>}
            </div>
            {practice?.id && (
              <button className="btn btn-primary" onClick={markComplete} disabled={practice.completed}>
                {practice.completed ? 'Completed' : 'Mark Complete'}
              </button>
            )}
          </div>
        </section>
      )}
    </div>
  )
}
