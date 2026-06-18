import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import LessonRunner from '../components/learn/LessonRunner'

export default function Media({ kind = 'song' }) {
  const isSong = kind === 'song'
  const [list, setList] = useState(null)
  const [adding, setAdding] = useState(false)
  const [form, setForm] = useState({ title: '', artist: '', source_url: '', text: '' })
  const [busy, setBusy] = useState(false)
  const [detail, setDetail] = useState(null)
  const [lesson, setLesson] = useState(null)
  const [completing, setCompleting] = useState(false)

  const load = () => api.mediaList(kind).then((l) => setList(Array.isArray(l) ? l : [])).catch(() => setList([]))
  useEffect(() => { load(); setDetail(null) }, [kind]) // eslint-disable-line

  const analyze = async () => {
    if (!form.text.trim()) return
    setBusy(true)
    try {
      await api.analyzeMedia({ kind, ...form })
      setForm({ title: '', artist: '', source_url: '', text: '' }); setAdding(false); load()
    } catch { /* noop */ } finally { setBusy(false) }
  }

  const openDetail = async (id) => {
    try { setDetail(await api.mediaDetail(id)) } catch { /* noop */ }
  }

  const startLesson = (l) => setLesson(l)

  const completeLesson = async (score, wordResults, report) => {
    if (!lesson) return
    setCompleting(true)
    try {
      await api.completeMediaLesson(lesson.id, { score, word_results: wordResults || [], report: report || null })
      setTimeout(() => { setLesson(null); if (detail) openDetail(detail.id) }, 1100)
    } catch { /* noop */ } finally { setCompleting(false) }
  }

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">{isSong ? 'Songs · Τραγούδια' : 'Video · Βίντεο'}</div>
          <h1>{isSong ? 'Learn from the' : 'Watch &'} <span style={{ color: 'var(--terra)' }}>{isSong ? 'music' : 'listen'}</span></h1>
          <p className="sub">{isSong
            ? 'Paste any Greek song’s lyrics and turn them into a lesson — vocabulary, lines, and pronunciation.'
            : 'Paste a transcript (e.g. Easy Greek) and study real, spoken Greek line by line.'}</p>
        </div>
        <button className="btn btn-primary" onClick={() => setAdding((a) => !a)}>{adding ? '✕ Cancel' : `＋ Add ${isSong ? 'song' : 'video'}`}</button>
      </div>

      <AnimatePresence>
        {adding && (
          <motion.div className="card" initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} exit={{ opacity: 0, height: 0 }}
            style={{ overflow: 'hidden', marginBottom: '1.2rem' }}>
            <div className="card-eyebrow">New {isSong ? 'song' : 'video'}</div>
            <div className="row wrap" style={{ gap: '0.6rem' }}>
              <input className="input" placeholder="Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} style={{ flex: 1, minWidth: 160 }} />
              {isSong && <input className="input" placeholder="Artist" value={form.artist} onChange={(e) => setForm({ ...form, artist: e.target.value })} style={{ flex: 1, minWidth: 140 }} />}
              <input className="input" placeholder="Source URL (optional)" value={form.source_url} onChange={(e) => setForm({ ...form, source_url: e.target.value })} style={{ flex: 1, minWidth: 160 }} />
            </div>
            <textarea className="input" style={{ width: '100%', minHeight: 140, marginTop: 10, resize: 'vertical' }}
              placeholder={isSong ? 'Paste the Greek lyrics…' : 'Paste the transcript…'}
              value={form.text} onChange={(e) => setForm({ ...form, text: e.target.value })} />
            <button className="btn btn-primary" style={{ marginTop: 10 }} onClick={analyze} disabled={busy || !form.text.trim()}>
              {busy ? 'Analyzing…' : '✦ Build lesson'}
            </button>
          </motion.div>
        )}
      </AnimatePresence>

      {list == null ? <div className="spinner" /> : (
        <div className="grid cols-3">
          {list.length === 0 && <div className="empty"><div className="big">{isSong ? '♪' : '▷'}</div>Nothing here yet — add one above.</div>}
          {list.map((m) => (
            <button key={m.id} className="card scenario-card" style={{ textAlign: 'left' }} onClick={() => openDetail(m.id)}>
              <div className="spread">
                <span className="tag-level">{m.level || 'A1'}</span>
                <span className="chip">{isSong ? '♪' : '▷'} {m.source || 'lesson'}</span>
              </div>
              <h3 className="headline" style={{ fontSize: '1.25rem', marginTop: 12 }}>{m.title}</h3>
              {m.artist && <div className="muted" style={{ fontSize: '0.85rem' }}>{m.artist}</div>}
              <div className="chip gold" style={{ marginTop: 12 }}>Open →</div>
            </button>
          ))}
        </div>
      )}

      {/* detail */}
      <AnimatePresence>
        {detail && !lesson && (
          <motion.div className="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onMouseDown={(e) => { if (e.target === e.currentTarget) setDetail(null) }}>
            <motion.div className="sheet" initial={{ y: 16, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 12, opacity: 0 }}>
              <div className="sheet-head">
                <div>
                  <div className="card-eyebrow" style={{ margin: 0 }}>{detail.artist || (isSong ? 'Song' : 'Video')}</div>
                  <h2 className="headline" style={{ fontSize: '1.6rem' }}>{detail.title}</h2>
                </div>
                <button className="btn btn-ghost btn-sm" onClick={() => setDetail(null)}>✕</button>
              </div>
              <div className="meander" style={{ margin: '0.4rem 0 1.1rem' }} />
              <div className="card-eyebrow">Lessons</div>
              {(detail.lessons || []).length === 0 && <p className="muted">No lessons were generated for this item.</p>}
              {(detail.lessons || []).map((l) => (
                <div className="lrow" key={l.id}>
                  <span className="lead">{isSong ? '♪' : '▷'}</span>
                  <span style={{ flex: 1 }}>{l.title || l.kind || `Lesson ${l.id}`}</span>
                  <button className="btn btn-primary btn-sm" onClick={() => startLesson(l)}>Start →</button>
                </div>
              ))}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* lesson runner */}
      <AnimatePresence>
        {lesson && (
          <motion.div className="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <motion.div className="sheet" initial={{ y: 16, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 12, opacity: 0 }}>
              <div className="sheet-head">
                <div><div className="card-eyebrow" style={{ margin: 0 }}>Media lesson</div><h2 className="headline" style={{ fontSize: '1.5rem' }}>{lesson.title || 'Lesson'}</h2></div>
                <button className="btn btn-ghost btn-sm" onClick={() => setLesson(null)}>✕ Close</button>
              </div>
              <div className="meander" style={{ margin: '0 0 1.1rem' }} />
              <LessonRunner
                loadExercises={() => api.mediaLessonExercises(lesson.id).then((r) => ({ exercises: r.exercises || [] }))}
                completing={completing}
                onComplete={completeLesson}
              />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
