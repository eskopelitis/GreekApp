import { memo, useCallback, useEffect, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { playGreekReference } from '../../utils/speech'
import MatchPairs from '../exercises/MatchPairs'

/**
 * The ~2-minute low-floor session (Phase 2 retention). A handful of
 * recognition items, instant on-tap feedback, no mastery gate and no mic — the
 * minimum daily action that still counts toward the streak and mastery pool.
 *
 * loadExercises(): Promise<{ exercises }>; onComplete(score, wordResults).
 */
const Choice = memo(function Choice({ choice, answer, picked, checked, onSelect }) {
  const isAnswer = String(choice).trim() === String(answer).trim()
  const isPicked = picked === choice
  let cls = 'il-choice'
  if (checked && isAnswer) cls += ' correct'
  else if (checked && isPicked && !isAnswer) cls += ' wrong'
  return (
    <button className={cls} disabled={checked} onClick={() => onSelect(choice)}>
      <span>{choice}</span>
    </button>
  )
})

export default function QuickSession({ loadExercises, onComplete, completing, onClose }) {
  const [exercises, setExercises] = useState(null)
  const [error, setError] = useState('')
  const [index, setIndex] = useState(0)
  const [picked, setPicked] = useState(null)
  const [checked, setChecked] = useState(false)
  const [results, setResults] = useState([])

  useEffect(() => {
    let active = true
    Promise.resolve(loadExercises())
      .then((data) => active && setExercises(data.exercises || []))
      .catch((e) => active && setError(e.message || 'Could not build the quick session.'))
    return () => { active = false }
  }, [loadExercises])

  const current = exercises?.[index]
  const done = exercises && index >= exercises.length
  const score = useMemo(() => {
    if (!results.length) return 0
    return Math.round((results.filter((r) => r.correct).length / results.length) * 100)
  }, [results])

  const select = useCallback((choice) => {
    if (checked || !current) return
    const correct = String(choice).trim() === String(current.answer).trim()
    setPicked(choice)
    setChecked(true)
    setResults((r) => [...r, { greek: current.greek, score: correct ? 100 : 0, correct }])
  }, [checked, current])

  const matchDone = useCallback((correct) => {
    if (checked || !current) return
    setChecked(true)
    setResults((r) => [...r, { greek: 'match_pairs', score: correct ? 100 : 0, correct }])
  }, [checked, current])

  const next = () => {
    setPicked(null)
    setChecked(false)
    setIndex((i) => i + 1)
  }

  if (error) {
    return <div className="alert alert-warn" style={{ margin: '1rem' }}>{error}</div>
  }
  if (!exercises) {
    return (
      <div className="il-wrap il-building">
        <div className="loading-spinner" />
        <p>Building your 2-minute session…</p>
      </div>
    )
  }

  if (done) {
    const wordResults = results.map((r) => ({ greek: r.greek, score: r.score }))
    return (
      <motion.div className="il-report" initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.2 }}>
        <div className="il-report-score mastered">
          <div className="il-report-number">{score}%</div>
          <div>
            <div className="il-report-title">Quick win logged</div>
            <p>{results.filter((r) => r.correct).length} of {results.length} correct · streak kept</p>
          </div>
        </div>
        <div className="il-actions">
          <button className="btn btn-primary il-cta" onClick={() => onComplete(score, wordResults)} disabled={completing}>
            {completing ? 'Saving…' : 'Save & close'}
          </button>
        </div>
      </motion.div>
    )
  }

  return (
    <div className="il-wrap il-mastery-shell">
      <div className="il-session-head">
        <div>
          <div className="il-session-kicker">Quick session · 2 min</div>
          <div className="il-session-title">Keep your momentum</div>
        </div>
        <div className="il-session-metric">{index + 1}/{exercises.length}</div>
      </div>

      <div className="il-topbar">
        <div className="il-progress"><div className="il-progress-fill" style={{ width: `${Math.round((index / exercises.length) * 100)}%` }} /></div>
        <button className="btn btn-ghost btn-sm" onClick={onClose}>Close</button>
      </div>

      <AnimatePresence initial={false}>
        <motion.div key={index} className="il-step" initial={{ opacity: 0, x: 12 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -8 }} transition={{ duration: 0.12, ease: [0.22, 1, 0.36, 1] }}>
          {current.type === 'match_pairs' ? (
            <MatchPairs pairs={current.pairs || []} onComplete={matchDone} />
          ) : (
            <div className="il-quiz">
              <div className="il-quiz-q">What does this mean?</div>
              <div className="il-quiz-prompt">
                <span>{current.prompt}</span>
                <button className="il-hear" onClick={(e) => { e.stopPropagation(); playGreekReference(current.greek).catch(() => {}) }} title="Hear it">Hear</button>
              </div>
              <div className="il-choices">
                {(current.choices || []).map((choice) => (
                  <Choice key={choice} choice={choice} answer={current.answer} picked={picked} checked={checked} onSelect={select} />
                ))}
              </div>
            </div>
          )}
        </motion.div>
      </AnimatePresence>

      {checked && current.type !== 'match_pairs' && (
        <div className={`il-feedback ${picked === current.answer ? 'ok' : 'no'}`}>
          {picked === current.answer ? <span>Correct.</span> : <span>Answer: <strong>{current.answer}</strong></span>}
        </div>
      )}
      {checked && current.type === 'match_pairs' && (
        <div className="il-feedback ok"><span>Pairs matched. Nice.</span></div>
      )}

      <div className="il-actions">
        {checked && (
          <button className="btn btn-primary il-cta" onClick={next}>
            {index + 1 >= exercises.length ? 'Finish →' : 'Continue →'}
          </button>
        )}
      </div>
    </div>
  )
}
