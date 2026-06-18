import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import Ring from '../components/kit/Ring'
import LessonRunner from '../components/learn/LessonRunner'

const KIND_GLYPH = {
  pronunciation: '◉', lesson: '✎', sentence_builder: '❝', conversation_challenge: '✺',
  checkpoint: '⚑', vocabulary: 'Λ', review: '↻', boss_challenge: '★',
}
const KIND_LABEL = {
  pronunciation: 'Voice', lesson: 'Lesson', sentence_builder: 'Build', conversation_challenge: 'Talk',
  checkpoint: 'Checkpoint', vocabulary: 'Words', review: 'Review', boss_challenge: 'Challenge',
}

// Fallback skeleton — only used if /api/learn/path is unreachable, so the page
// still renders. The backend is the source of truth for unlock state.
const FALLBACK_UNITS = [
  { id: 'A1-U01', tone: 'terra', eyebrow: 'A1 · Survival Greek', title: 'Start Speaking Greek', nodes: [
    { kind: 'pronunciation', caption: 'Alphabet & First Sounds' }, { kind: 'lesson', caption: 'Greetings & Intros' },
    { kind: 'sentence_builder', caption: 'Name & Origin' }, { kind: 'conversation_challenge', caption: 'Meeting Someone' },
    { kind: 'checkpoint', caption: 'Unit 1 Checkpoint' }] },
  { id: 'A1-U02', tone: 'aegean', eyebrow: 'A1 · Survival Greek', title: 'Café and Food', nodes: [
    { kind: 'vocabulary', caption: 'Café & Food Words' }, { kind: 'lesson', caption: 'Ordering at a Café' },
    { kind: 'sentence_builder', caption: 'Accusative Orders' }, { kind: 'conversation_challenge', caption: 'At the Café' },
    { kind: 'checkpoint', caption: 'Unit 2 Checkpoint' }] },
]

function buildLocalPath(progress) {
  let prevDone = true
  const units = FALLBACK_UNITS.map((u) => ({
    ...u, locked: false,
    nodes: u.nodes.map((n, i) => {
      const key = `${u.id}-${i}`
      const stored = progress[key] || {}
      const done = stored.status === 'completed'
      const status = done ? 'completed' : prevDone ? 'current' : 'locked'
      prevDone = prevDone && done
      return { key, unit_id: u.id, kind: n.kind, caption: n.caption, status, attempted: stored.status === 'attempted', score: stored.score || 0, near_checkpoint: u.nodes[i + 1]?.kind === 'checkpoint' }
    }),
  }))
  const total = units.reduce((a, u) => a + u.nodes.length, 0)
  const completed = units.reduce((a, u) => a + u.nodes.filter((n) => n.status === 'completed').length, 0)
  return { level: 'A1', scope: 'A1→A2', units, total, completed, percent: total ? Math.round((completed / total) * 100) : 0 }
}

export default function Journey() {
  const [path, setPath] = useState(null)
  const [active, setActive] = useState(null)
  const [completing, setCompleting] = useState(false)
  const [reward, setReward] = useState(null)

  const loadPath = () => api.learnPath()
    .then(setPath)
    .catch(() => api.learnProgress().then((p) => setPath(buildLocalPath(p || {}))).catch(() => setPath(buildLocalPath({}))))

  useEffect(() => { loadPath() }, [])

  const open = (node) => { if (node.status === 'locked') return; setActive(node) }

  const complete = async (score, wordResults, report, attempts) => {
    if (!active) return
    setCompleting(true)
    try {
      const res = await api.completeLearnNode({
        node_key: active.key, unit_id: active.unit_id, kind: active.kind, caption: active.caption,
        attempts: attempts || [], score, word_results: wordResults || [], report: report || null,
      })
      const passed = res?.passed !== false
      setReward(passed
        ? { icon: active.kind === 'checkpoint' ? '⚑' : '✓', title: active.kind === 'checkpoint' ? 'Checkpoint cleared!' : `${active.caption} ✓`, sub: `${Math.round(res?.score ?? score)}% · unlocked next` }
        : { icon: '↻', title: 'Keep practising', sub: `${Math.round(res?.score ?? score)}% · revisit to pass the gate` })
      await loadPath()
      setTimeout(() => setActive(null), 1200)
    } catch { /* keep open */ } finally { setCompleting(false) }
  }

  if (!path) return <div className="spinner" />

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">Guided path</div>
          <h1>Your road to <span style={{ color: 'var(--terra)' }}>fluency</span></h1>
          <p className="sub">{path.completed} of {path.total} {path.scope || 'A1→A2'} steps complete. Each gate is graded by the coach — clear it to unlock the next.</p>
        </div>
        <div className="card raise" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <Ring value={path.percent} size={76} stroke={8}><div className="ring-num">{path.percent}%</div></Ring>
          <div>
            <div className="tag-level">{path.level || 'A1'}</div>
            <div className="muted" style={{ fontSize: '0.8rem', marginTop: 4 }}>{path.scope || 'guided path'}</div>
          </div>
        </div>
      </div>

      <div className="journey">
        {path.units.map((unit) => (
          <section className={`unit ${unit.tone}${unit.locked ? ' locked' : ''}`} key={unit.id}>
            <div className="unit-head">
              <div className="unit-no">{unit.id.slice(-1)}</div>
              <div>
                <div className="card-eyebrow" style={{ margin: 0 }}>{unit.eyebrow}{unit.locked ? ' · locked' : ''}</div>
                <h2 className="headline" style={{ fontSize: '1.5rem' }}>{unit.title}</h2>
              </div>
            </div>
            <div className="track">
              {unit.nodes.map((node) => (
                <button key={node.key} className={`node ${node.status}`} onClick={() => open(node)}
                  disabled={node.status === 'locked'} aria-label={`${node.caption} — ${node.status}`}>
                  <span className="node-dot">
                    {node.status === 'completed' ? '✓' : node.status === 'locked' ? '🔒' : (KIND_GLYPH[node.kind] || '•')}
                    {node.status === 'current' && <span className="star" aria-hidden="true">{node.attempted ? '↻' : '✦'}</span>}
                  </span>
                  <span className="node-cap">{node.caption}</span>
                  <span className="node-kind">{node.attempted && node.status === 'current' ? 'retry' : (KIND_LABEL[node.kind] || node.kind)}</span>
                </button>
              ))}
            </div>
          </section>
        ))}
      </div>

      <AnimatePresence>
        {active && (
          <motion.div className="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onMouseDown={(e) => { if (e.target === e.currentTarget) setActive(null) }}>
            <motion.div className="sheet" initial={{ y: 18, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 12, opacity: 0 }}
              transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}>
              <div className="sheet-head">
                <div>
                  <div className="card-eyebrow" style={{ margin: 0 }}>{active.unit_id} · {(KIND_LABEL[active.kind] || active.kind)}</div>
                  <h2 className="headline" style={{ fontSize: '1.6rem' }}>{active.caption}</h2>
                </div>
                <button className="btn btn-ghost btn-sm" onClick={() => setActive(null)}>✕ Close</button>
              </div>
              <div className="meander" style={{ margin: '0 0 1.1rem' }} />
              <LessonRunner
                loadExercises={() => api.learnNodeLesson({
                  node_key: active.key, unit_id: active.unit_id, kind: active.kind,
                  caption: active.caption, near_checkpoint: active.near_checkpoint || false,
                })}
                completing={completing}
                onComplete={complete}
              />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {reward && <Reward reward={reward} onDone={() => setReward(null)} />}
      </AnimatePresence>
    </div>
  )
}

function Reward({ reward, onDone }) {
  useEffect(() => { const t = setTimeout(onDone, 2400); return () => clearTimeout(t) }, [onDone])
  return (
    <motion.div className="toast" initial={{ y: 30, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 20, opacity: 0 }}>
      <span className="ic" aria-hidden="true">{reward.icon || '⚑'}</span>
      <div><b>{reward.title}</b> <span className="muted" style={{ color: 'var(--gold-soft)' }}>· {reward.sub}</span></div>
    </motion.div>
  )
}
