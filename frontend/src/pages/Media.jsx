import { useEffect, useMemo, useState } from 'react'
import { createPortal } from 'react-dom'
import { AnimatePresence, motion } from 'framer-motion'
import api from '../api'
import { useAudio } from '../hooks/useAudio'
import { playReference, getOrFetchTTS } from '../utils/speech'
import ScoreRing from '../components/ScoreRing'
import WaveformDisplay from '../components/WaveformDisplay'
import InteractiveLesson from '../components/InteractiveLesson'

const KIND_META = {
  song: {
    title: 'Songs',
    greek: 'Τραγούδια',
    subtitle: 'Paste a Greek song — get vocab, level tags, and staged lessons until you know the whole thing.',
    placeholder: 'Paste the full Greek lyrics here…',
    titleLabel: 'Song title',
    secondaryLabel: 'Artist (optional)',
    cta: 'Analyze song',
    empty: 'No songs yet. Paste lyrics above to build your first lesson plan.',
  },
  video: {
    title: 'Video',
    greek: 'Βίντεο',
    subtitle: 'Paste an EasyGreek-style transcript — learn the vocab, then practice answering the questions they ask.',
    placeholder: 'Paste the YouTube transcript here (timestamps are fine — they get cleaned)…',
    titleLabel: 'Video title',
    secondaryLabel: 'YouTube URL (optional)',
    cta: 'Analyze video',
    empty: 'No videos yet. Paste a transcript above to start.',
  },
}

const LEVEL_CLASS = { A1: 'lv-a1', A2: 'lv-a2', B1: 'lv-b1', B2: 'lv-b2', C1: 'lv-c1', C2: 'lv-c2' }

function LevelChip({ level }) {
  if (!level) return null
  return <span className={`media-level ${LEVEL_CLASS[level] || 'lv-a1'}`}>{level}</span>
}

function HearButton({ text }) {
  const [busy, setBusy] = useState(false)
  const hear = async () => {
    if (!text) return
    setBusy(true)
    try { await playReference({ text, purpose: 'reference' }) } catch { /* optional */ } finally { setBusy(false) }
  }
  return (
    <button className="media-hear-btn" onClick={hear} disabled={busy} title="Hear it">
      {busy ? '…' : '▶ Hear'}
    </button>
  )
}

// ── A single lesson the learner works through ───────────────────────────────
function LessonRunner({ lesson, onComplete, completing }) {
  const items = lesson.payload?.items || []
  const isSpeaking = lesson.kind === 'speaking'
  const isResponse = lesson.kind === 'response'

  const { isRecording, audioUrl, duration, waveformData, startRecording, stopRecording, playAudio } = useAudio()
  const [activeIdx, setActiveIdx] = useState(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [scores, setScores] = useState({}) // idx -> score
  const [selfRating, setSelfRating] = useState(null)

  // Warm the TTS cache for every word/line in this lesson the moment it opens,
  // sequentially so we don't hammer the cloud voice. By the time the learner
  // taps "Hear", the clip is already fetched (and the server has it on disk for
  // every future session), so playback is effectively instant.
  useEffect(() => {
    let cancelled = false
    const texts = items.map((it) => it.greek || it.greek_starter).filter(Boolean)
    ;(async () => {
      for (const t of texts) {
        if (cancelled) break
        try { await getOrFetchTTS(t, { purpose: 'reference' }) } catch { /* best effort */ }
      }
    })()
    return () => { cancelled = true }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lesson.id])

  const recordToggle = async (idx, greek, ipa) => {
    if (isRecording && activeIdx === idx) {
      const blob = await stopRecording()
      setActiveIdx(null)
      if (!blob || !greek) return
      setAnalyzing(true)
      try {
        const res = await api.analyzePronunciation(blob, greek, ipa || '', lesson.kind)
        setScores((s) => ({ ...s, [idx]: res.score }))
      } catch { /* ignore */ } finally { setAnalyzing(false) }
    } else {
      setActiveIdx(idx)
      await startRecording()
    }
  }

  const recordedScores = Object.values(scores)
  const avgScore = recordedScores.length
    ? Math.round(recordedScores.reduce((a, b) => a + b, 0) / recordedScores.length)
    : null

  const finish = () => {
    let score = 85
    if (isSpeaking && avgScore != null) score = avgScore
    else if (selfRating != null) score = selfRating
    onComplete(score)
  }

  const canFinish = isSpeaking ? recordedScores.length > 0 : (isResponse ? true : selfRating != null)

  return (
    <div className="media-runner">
      <p className="media-runner-instr">{lesson.payload?.instructions}</p>

      <div className="media-item-list">
        {items.map((it, idx) => {
          const greek = it.greek || it.greek_starter || ''
          const english = it.english || it.prompt_en || it.note || ''
          return (
            <div className="media-item" key={idx}>
              <div className="media-item-main">
                <div className="media-item-greek">
                  {it.prompt_en && !it.greek ? (
                    <span className="media-prompt">{it.prompt_en}</span>
                  ) : (
                    greek
                  )}
                  <LevelChip level={it.level} />
                  {it.pos && <span className="media-pos">{it.pos}</span>}
                </div>
                {english && it.greek && <div className="media-item-en">{english}</div>}
                {it.greek_starter && <div className="media-item-en">starter: <em>{it.greek_starter}</em></div>}
                {it.note && it.greek && <div className="media-item-note">{it.note}</div>}
              </div>
              <div className="media-item-actions">
                {greek && <HearButton text={greek} />}
                {(isSpeaking || isResponse) && (
                  <button
                    className={`btn btn-sm ${isRecording && activeIdx === idx ? 'btn-secondary' : 'btn-aegean'}`}
                    onClick={() => recordToggle(idx, isSpeaking ? greek : '', it.ipa)}
                    disabled={analyzing}
                  >
                    {isRecording && activeIdx === idx ? `◼ Stop (${duration}s)` : '● Record'}
                  </button>
                )}
                {scores[idx] != null && <span className="media-item-score">{Math.round(scores[idx])}%</span>}
              </div>
            </div>
          )
        })}
      </div>

      {(isSpeaking || isResponse) && (
        <div className="media-rec-strip">
          <WaveformDisplay data={waveformData} isRecording={isRecording} height={44} />
          {audioUrl && <button className="btn btn-ghost btn-sm" onClick={() => playAudio()}>▶ Replay</button>}
          {avgScore != null && <ScoreRing score={avgScore} size={56} />}
        </div>
      )}

      {!isSpeaking && !isResponse && (
        <div className="media-selfrate">
          <span>How well do you know these?</span>
          <button className={`btn btn-sm ${selfRating === 60 ? 'btn-secondary' : 'btn-ghost'}`} onClick={() => setSelfRating(60)}>Still learning</button>
          <button className={`btn btn-sm ${selfRating === 90 ? 'btn-primary' : 'btn-ghost'}`} onClick={() => setSelfRating(90)}>I know these</button>
        </div>
      )}
      {isResponse && (
        <div className="media-selfrate">
          <span>Happy with your answer?</span>
          <button className={`btn btn-sm ${selfRating === 70 ? 'btn-secondary' : 'btn-ghost'}`} onClick={() => setSelfRating(70)}>Needs work</button>
          <button className={`btn btn-sm ${selfRating === 90 ? 'btn-primary' : 'btn-ghost'}`} onClick={() => setSelfRating(90)}>Sounded good</button>
        </div>
      )}

      <button className="btn btn-primary" onClick={finish} disabled={!canFinish || completing}>
        {completing ? 'Saving…' : 'Complete lesson ✓'}
      </button>
    </div>
  )
}

function LessonRail({ item, onComplete, completingId }) {
  const [activeLesson, setActiveLesson] = useState(null)
  const lessons = item.lessons || []

  useEffect(() => {
    setActiveLesson(null)
  }, [item.id, item.lesson_done])

  const KIND_ICON = { vocab: '◈', phrases: '❝', comprehension: '◉', speaking: '✺', response: '✦' }
  const interactive = activeLesson && (activeLesson.kind === 'vocab' || activeLesson.kind === 'phrases')

  const overlay = (
    <AnimatePresence>
      {activeLesson && (
        <motion.div
          className="lesson-overlay"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.15 }}
          onClick={(e) => { if (e.target === e.currentTarget) setActiveLesson(null) }}
        >
          <motion.div
            className="lesson-overlay-panel card"
            initial={{ scale: 0.96, y: 20, opacity: 0 }}
            animate={{ scale: 1, y: 0, opacity: 1 }}
            exit={{ scale: 0.97, y: 10, opacity: 0 }}
            transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
          >
            <div className="lesson-overlay-head">
              <div>
                <div className="fcard-eyebrow">{item.kind} lesson</div>
                <h2 style={{ margin: '2px 0 0' }}>{activeLesson.title}</h2>
              </div>
              <button className="btn btn-ghost btn-sm lesson-overlay-close" onClick={() => setActiveLesson(null)}>✕</button>
            </div>
            {interactive ? (
              <InteractiveLesson
                loadExercises={() => api.mediaLessonExercises(activeLesson.id)}
                completing={completingId === activeLesson.id}
                onComplete={(score, wordResults, report) => onComplete(activeLesson, score, wordResults, report)}
              />
            ) : (
              <LessonRunner
                lesson={activeLesson}
                completing={completingId === activeLesson.id}
                onComplete={(score) => onComplete(activeLesson, score)}
              />
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )

  return (
    <>
      <div className="media-rail">
        {lessons.map((lesson) => {
          const locked = lesson.status === 'locked'
          const done = lesson.status === 'done'
          return (
            <div className={`media-lesson-card ${lesson.status}`} key={lesson.id}>
              <button
                className="media-lesson-head"
                onClick={() => !locked && setActiveLesson(lesson)}
                disabled={locked}
              >
                <span className="media-lesson-icon">{done ? '✓' : locked ? '🔒' : KIND_ICON[lesson.kind] || '●'}</span>
                <span className="media-lesson-title">{lesson.title}</span>
                {done && lesson.score > 0 && <span className="media-item-score">{Math.round(lesson.score)}%</span>}
                <span className="media-lesson-count">{(lesson.payload?.items || []).length} items</span>
              </button>
            </div>
          )
        })}
      </div>
      {createPortal(overlay, document.body)}
    </>
  )
}

function PasteForm({ meta, kind, onCreated }) {
  const [title, setTitle] = useState('')
  const [secondary, setSecondary] = useState('')
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const submit = async () => {
    if (!text.trim()) { setError('Paste the text first.'); return }
    setBusy(true); setError('')
    try {
      const payload = { kind, title: title.trim(), text: text.trim() }
      if (kind === 'song') payload.artist = secondary.trim()
      else payload.source_url = secondary.trim()
      const item = await api.analyzeMedia(payload)
      setTitle(''); setSecondary(''); setText('')
      onCreated(item)
    } catch (e) {
      setError(e.message || 'Could not analyze that text.')
    } finally { setBusy(false) }
  }

  return (
    <div className="card card-glass media-paste">
      <div className="section-title">{meta.cta}</div>
      <div className="media-paste-row">
        <input className="input-field" placeholder={meta.titleLabel} value={title} onChange={(e) => setTitle(e.target.value)} />
        <input className="input-field" placeholder={meta.secondaryLabel} value={secondary} onChange={(e) => setSecondary(e.target.value)} />
      </div>
      <textarea
        className="input-field media-textarea"
        placeholder={meta.placeholder}
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={8}
      />
      {error && <div className="alert alert-warn" style={{ marginTop: '0.6rem' }}><span>⚠</span><span>{error}</span></div>}
      <button className="btn btn-primary" onClick={submit} disabled={busy} style={{ marginTop: '0.85rem' }}>
        {busy ? 'Analyzing…' : `✦ ${meta.cta}`}
      </button>
    </div>
  )
}

export default function Media({ kind = 'song' }) {
  const meta = KIND_META[kind]
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [selected, setSelected] = useState(null)
  const [completingId, setCompletingId] = useState(null)

  const load = () => {
    setLoading(true)
    api.mediaList(kind)
      .then(setItems)
      .catch(() => setItems([]))
      .finally(() => setLoading(false))
  }

  useEffect(() => { load(); setSelected(null) }, [kind])

  const openItem = async (id) => {
    try { setSelected(await api.mediaDetail(id)) } catch { /* ignore */ }
  }

  const handleCreated = (item) => {
    setItems((prev) => [item, ...prev])
    setSelected(item)
  }

  const handleComplete = async (lesson, score, wordResults, report) => {
    setCompletingId(lesson.id)
    try {
      await api.completeMediaLesson(lesson.id, { score, word_results: wordResults || [], report: report || null })
      const fresh = await api.mediaDetail(selected.id)
      setSelected(fresh)
      setItems((prev) => prev.map((it) => (it.id === fresh.id
        ? { ...it, lesson_done: fresh.lesson_done, lesson_total: fresh.lesson_total } : it)))
    } catch { /* ignore */ } finally { setCompletingId(null) }
  }

  const handleDelete = async (id, e) => {
    e.stopPropagation()
    if (!window.confirm('Delete this and its lessons?')) return
    try {
      await api.deleteMedia(id)
      setItems((prev) => prev.filter((it) => it.id !== id))
      if (selected?.id === id) setSelected(null)
    } catch { /* ignore */ }
  }

  const analysis = selected?.analysis
  const progressPct = useMemo(() => {
    if (!selected?.lesson_total) return 0
    return Math.round((selected.lesson_done / selected.lesson_total) * 100)
  }, [selected])

  return (
    <div>
      <div className="anim-fade">
        <div className="page-title">{meta.title} <span className="media-title-greek">{meta.greek}</span></div>
        <p className="page-subtitle">{meta.subtitle}</p>
      </div>

      <PasteForm meta={meta} kind={kind} onCreated={handleCreated} />

      {selected ? (
        <div className="card media-detail anim-fade" style={{ marginTop: '1.2rem' }}>
          <div className="media-detail-head">
            <div>
              <div className="fcard-eyebrow">{kind === 'song' ? 'Song' : 'Video'} · {analysis?.source === 'fallback' ? 'local analysis' : 'AI analysis'}</div>
              <h2 style={{ margin: '2px 0' }}>{selected.title} <LevelChip level={selected.level} /></h2>
              {analysis?.summary_en && <p className="media-summary">{analysis.summary_en}</p>}
            </div>
            <button className="btn btn-ghost btn-sm" onClick={() => setSelected(null)}>✕ Close</button>
          </div>

          <div className="media-progress">
            <div className="media-progress-bar"><div className="media-progress-fill" style={{ width: `${progressPct}%` }} /></div>
            <span>{selected.lesson_done}/{selected.lesson_total} lessons · {progressPct}%</span>
          </div>

          {analysis?.grammar_notes?.length > 0 && (
            <details className="media-grammar">
              <summary>Grammar in this {kind} ({analysis.grammar_notes.length})</summary>
              {analysis.grammar_notes.map((g, i) => (
                <div key={i} className="media-grammar-item"><strong>{g.point}</strong><span>{g.explanation}</span></div>
              ))}
            </details>
          )}

          <LessonRail item={selected} onComplete={handleComplete} completingId={completingId} />
        </div>
      ) : (
        <div className="media-grid anim-fade anim-delay-1" style={{ marginTop: '1.2rem' }}>
          {loading ? (
            <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem' }}><div className="loading-spinner" /></div>
          ) : items.length === 0 ? (
            <div className="card" style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2.5rem' }}>{meta.empty}</div>
          ) : (
            items.map((item) => {
              const pct = item.lesson_total ? Math.round((item.lesson_done / item.lesson_total) * 100) : 0
              return (
                <button className="media-card" key={item.id} onClick={() => openItem(item.id)}>
                  <div className="media-card-top">
                    <span className="media-card-icon">{kind === 'song' ? '♪' : '▶'}</span>
                    <LevelChip level={item.level} />
                    <span className="media-card-del" onClick={(e) => handleDelete(item.id, e)} title="Delete">✕</span>
                  </div>
                  <div className="media-card-title">{item.title}</div>
                  {item.artist && <div className="media-card-sub">{item.artist}</div>}
                  <div className="media-progress-bar sm"><div className="media-progress-fill" style={{ width: `${pct}%` }} /></div>
                  <div className="media-card-meta">{item.lesson_done}/{item.lesson_total} lessons</div>
                </button>
              )
            })
          )}
        </div>
      )}
    </div>
  )
}
