import { memo, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import { useAudio } from '../hooks/useAudio'
import { playReference, getOrFetchTTS } from '../utils/speech'
import { dictationCorrect } from '../utils/score'
import MatchPairs from './exercises/MatchPairs'

const PASS_SCORE = 85
const PASS_WORD_SCORE = 80
const QUESTIONS_PER_ROUND = 10
const SPEAK_PASS = 70
const SHAPE_LABELS = {
  new_concept: 'New concept',
  consolidation: 'Consolidation',
  story: 'Story · input',
  conversation_heavy: 'Conversation',
}
// Types that count as a scored question in a round. The Phase 4 input-half types
// (dictation, match_pairs, picture_choice, dialogue_cloze, shadow, comprehension)
// join the original set.
const SCORED_TYPES = new Set([
  'warmup_recognition', 'choose_meaning', 'choose_word', 'fill_blank', 'speak', 'recall',
  'dictation', 'match_pairs', 'picture_choice', 'dialogue_cloze', 'shadow', 'comprehension',
  'listening_comprehension',
])
// Choice-based types share the exact ChoiceButton tap-to-check flow.
const CHOICE_TYPES = new Set(['choose_meaning', 'choose_word', 'fill_blank', 'picture_choice', 'dialogue_cloze', 'comprehension', 'listening_comprehension'])
// Types that need an explicit "Check" press (typed / spoken), not tap-to-check.
const CHECK_TYPES = new Set(['speak', 'shadow', 'recall', 'dictation'])

function tallyKey(ex) {
  return normalizeWord(ex?.greek) || ex?.prompt || ex?.type || 'item'
}

function shuffle(list, salt = 0) {
  const copy = [...list]
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.abs(Math.sin((i + 1) * 9301 + salt * 49297) * 233280) % (i + 1)
    const idx = Math.floor(j)
    ;[copy[i], copy[idx]] = [copy[idx], copy[i]]
  }
  return copy
}

function normalizeWord(text) {
  return String(text || '').trim().toLowerCase()
}

function cleanText(value) {
  const text = String(value ?? '').trim()
  if (!text || text === 'Meaning generated from context') return ''
  return text
}

function firstText(...values) {
  for (const value of values) {
    const text = cleanText(value)
    if (text) return text
  }
  return ''
}

function meaningFor(ex) {
  if (!ex) return ''
  return firstText(
    ex.english,
    ex.english_meaning,
    ex.meaning,
    ex.translation,
    ex.gloss,
    ex.definition,
    ex.prompt_en,
    ex.type === 'learn' ? ex.answer : '',
  )
}

function stageState(phase, target) {
  if (phase === target) return 'active'
  if (target === 'study') return phase === 'quiz' || phase === 'report' ? 'done' : 'idle'
  if (target === 'quiz') return phase === 'report' ? 'done' : 'idle'
  return phase === 'report' ? 'active' : 'idle'
}

function scoredQuestion(ex) {
  return SCORED_TYPES.has(ex?.type)
}

function countsForMastery(ex) {
  return ex?.counts_for_mastery !== false && !ex?.coached
}

function questionKey(ex) {
  return `${normalizeWord(ex?.greek)}|${ex?.type}|${ex?.prompt || ''}`
}

function wordLabel(greek, exercises) {
  const match = exercises.find((e) => normalizeWord(e.greek) === normalizeWord(greek) && e.english)
  return match?.english || ''
}

function makeVariantFromLearn(learn, type, salt = 0) {
  const greek = learn.greek || ''
  const english = learn.english || ''
  const distractorsEn = ['the city', 'today', 'the person', 'the answer', 'a feeling'].filter((d) => d !== english)
  const distractorsEl = ['σήμερα', 'άνθρωπος', 'χώρα', 'ερώτηση', 'ιστορία'].filter((d) => d !== greek)
  if (type === 'choose_meaning' && english) {
    return {
      type,
      greek,
      english,
      prompt: greek,
      answer: english,
      choices: shuffle([english, ...distractorsEn].slice(0, 4), salt),
    }
  }
  if (type === 'choose_word' && english) {
    return {
      type,
      greek,
      english,
      prompt: english,
      answer: greek,
      choices: shuffle([greek, ...distractorsEl].slice(0, 4), salt),
    }
  }
  if (type === 'fill_blank' && learn.example_el && greek && learn.example_el.includes(greek)) {
    return {
      type,
      greek,
      english,
      prompt: learn.example_el.replace(greek, '_____', 1),
      prompt_en: learn.example_en || '',
      answer: greek,
      choices: shuffle([greek, ...distractorsEl].slice(0, 4), salt),
    }
  }
  return {
    type: 'recall',
    greek,
    english,
    prompt: greek,
    answer: greek,
  }
}

function buildRound({ exercises, roundIndex, sessionResults, answeredKeys }) {
  const learn = exercises.filter((e) => e.type === 'learn' && e.greek)
  const scored = exercises.filter(scoredQuestion)
  const weakWords = Object.entries(sessionResults)
    .filter(([, r]) => r.total > 0 && Math.round((r.correct / r.total) * 100) < PASS_WORD_SCORE)
    .map(([greek]) => normalizeWord(greek))

  let candidates = scored
  if (roundIndex > 1 && weakWords.length) {
    const focused = scored.filter((e) => weakWords.includes(normalizeWord(e.greek)))
    candidates = focused.length ? focused : scored
  }

  const fresh = candidates.filter((e) => !answeredKeys.has(questionKey(e)))
  const source = fresh.length ? fresh : candidates
  let round
  if (roundIndex === 1 && source.some((e) => e.onboarding_priority || e.onboarding_order != null)) {
    round = [...source]
      .sort((a, b) => (a.onboarding_order ?? 999) - (b.onboarding_order ?? 999))
      .slice(0, QUESTIONS_PER_ROUND)
  } else {
    round = shuffle(source, roundIndex).slice(0, QUESTIONS_PER_ROUND)
  }

  const need = QUESTIONS_PER_ROUND - round.length
  if (need > 0 && learn.length) {
    const variantTypes = roundIndex % 2 === 0
      ? ['fill_blank', 'choose_word', 'choose_meaning']
      : ['choose_meaning', 'fill_blank', 'choose_word']
    const sourceWords = weakWords.length
      ? learn.filter((l) => weakWords.includes(normalizeWord(l.greek)))
      : learn
    for (let i = 0; i < need; i += 1) {
      const src = sourceWords[i % sourceWords.length]
      const type = variantTypes[i % variantTypes.length]
      round.push(makeVariantFromLearn(src, type, roundIndex + i))
    }
  }

  return round.filter(Boolean).slice(0, QUESTIONS_PER_ROUND)
}

function buildReport({ sessionResults, roundStats, exercises, dimensionResults = {} }) {
  const dimensions = {}
  for (const [dim, r] of Object.entries(dimensionResults)) {
    dimensions[dim] = {
      correct: r.correct,
      total: r.total,
      score: r.total ? Math.round((r.correct / r.total) * 100) : 0,
    }
  }
  const wordRows = Object.entries(sessionResults).map(([greek, r]) => {
    const score = r.total ? Math.round((r.correct / r.total) * 100) : 0
    return {
      greek,
      english: wordLabel(greek, exercises),
      score,
      correct: r.correct,
      total: r.total,
      mastered: score >= PASS_WORD_SCORE,
    }
  })
  const total = roundStats.reduce((sum, r) => sum + r.total, 0)
  const correct = roundStats.reduce((sum, r) => sum + r.correct, 0)
  const score = total ? Math.round((correct / total) * 100) : 0
  const weakWords = wordRows.filter((w) => !w.mastered)
  return {
    score,
    correct,
    total,
    rounds: roundStats.length,
    wordRows: wordRows.sort((a, b) => a.score - b.score),
    weakWords,
    dimensions,
    mastered: score >= PASS_SCORE && weakWords.length === 0,
  }
}

function tally(base, greek, correct) {
  if (!greek) return base
  const key = greek
  const prev = base[key] || { correct: 0, total: 0 }
  return { ...base, [key]: { correct: prev.correct + (correct ? 1 : 0), total: prev.total + 1 } }
}

export default function InteractiveLesson({ loadExercises, onComplete, completing }) {
  const [exercises, setExercises] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [phase, setPhase] = useState('loading')
  const [studyIndex, setStudyIndex] = useState(0)
  const [roundIndex, setRoundIndex] = useState(1)
  const [roundQuestions, setRoundQuestions] = useState([])
  const [questionIndex, setQuestionIndex] = useState(0)
  const [picked, setPicked] = useState(null)
  const [checked, setChecked] = useState(false)
  const [speakScore, setSpeakScore] = useState(null)
  const [sessionResults, setSessionResults] = useState({})
  const [roundResults, setRoundResults] = useState({})
  const [roundStats, setRoundStats] = useState([])
  const [dimensionResults, setDimensionResults] = useState({})
  const [answeredKeys, setAnsweredKeys] = useState(new Set())
  const [report, setReport] = useState(null)
  const [lessonShape, setLessonShape] = useState(null)
  const [shapeReason, setShapeReason] = useState('')
  const finishedRef = useRef(false)
  const answerLockedRef = useRef(false)

  useEffect(() => {
    let active = true
    setExercises(null)
    setLoadError('')
    setLessonShape(null)
    setShapeReason('')
    setPhase('loading')
    setStudyIndex(0)
    setRoundIndex(1)
    setRoundQuestions([])
    setQuestionIndex(0)
    setPicked(null)
    setChecked(false)
    setSpeakScore(null)
    setSessionResults({})
    setRoundResults({})
    setRoundStats([])
    setDimensionResults({})
    setAnsweredKeys(new Set())
    setReport(null)
    finishedRef.current = false
    answerLockedRef.current = false

    Promise.resolve(loadExercises())
      .then((data) => {
        if (!active) return
        const ex = data.exercises || []
        setLessonShape(data.lesson_shape || null)
        setShapeReason(data.shape_reason || '')
        setExercises(ex)
        ex.forEach((e) => { if (e.greek) getOrFetchTTS(e.greek, { purpose: 'reference' }).catch(() => {}) })
        setPhase(ex.some((e) => e.type === 'learn') ? 'study' : 'quiz')
      })
      .catch((e) => active && setLoadError(e.message || 'Could not build the lesson.'))
    return () => { active = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loadExercises])

  const learnSteps = useMemo(() => (exercises || []).filter((e) => e.type === 'learn'), [exercises])
  const scoredSteps = useMemo(() => (exercises || []).filter(scoredQuestion), [exercises])
  const currentStudy = learnSteps[studyIndex]
  const currentQuestion = roundQuestions[questionIndex]
  const studyProgress = learnSteps.length
    ? Math.round(((studyIndex + 1) / learnSteps.length) * 100)
    : 0
  const quizProgress = roundQuestions.length
    ? Math.round(((questionIndex + (checked ? 1 : 0)) / roundQuestions.length) * 100)
    : 0
  const sessionTitle = phase === 'study'
    ? 'Learn the meaning first'
    : phase === 'quiz'
      ? `Round ${roundIndex}`
      : 'Performance report'
  const sessionMetric = phase === 'quiz'
    ? `${questionIndex + 1}/${roundQuestions.length || QUESTIONS_PER_ROUND}`
    : phase === 'study'
      ? `${studyIndex + 1}/${learnSteps.length || 1}`
      : `${PASS_SCORE}%`

  useEffect(() => {
    if (phase !== 'quiz' || !exercises || roundQuestions.length) return
    setRoundQuestions(buildRound({ exercises, roundIndex, sessionResults, answeredKeys }))
  }, [phase, exercises, roundIndex, roundQuestions.length, sessionResults, answeredKeys])

  const startQuiz = () => {
    setPhase('quiz')
    setRoundQuestions([])
    setQuestionIndex(0)
    setPicked(null)
    setChecked(false)
    setSpeakScore(null)
    answerLockedRef.current = false
  }

  const startMoreQuestions = () => {
    setRoundIndex((r) => r + 1)
    setRoundResults({})
    setRoundQuestions([])
    setQuestionIndex(0)
    setPicked(null)
    setChecked(false)
    setSpeakScore(null)
    setReport(null)
    answerLockedRef.current = false
    setPhase('quiz')
  }

  const finishMastered = () => {
    if (finishedRef.current || !report?.mastered) return
    finishedRef.current = true
    const wordResults = report.wordRows.map((w) => ({ greek: w.greek, score: w.score }))
    onComplete(report.score, wordResults, report)
  }

  const canCheck = !currentQuestion ? false
    : (currentQuestion.type === 'speak' || currentQuestion.type === 'shadow') ? speakScore != null
      : currentQuestion.type === 'recall' ? true
        : currentQuestion.type === 'dictation' ? Boolean(String(picked || '').trim())
          : picked != null

  const getCurrentCorrect = useCallback((choice = picked) => {
    if (!currentQuestion) return false
    if (currentQuestion.type === 'warmup_recognition') return true
    if (currentQuestion.type === 'speak' || currentQuestion.type === 'shadow') return (speakScore ?? 0) >= SPEAK_PASS
    if (currentQuestion.type === 'recall') return true
    if (currentQuestion.type === 'dictation') {
      return dictationCorrect(choice, currentQuestion.answer, currentQuestion.variants)
    }
    return String(choice).trim() === String(currentQuestion.answer).trim()
  }, [currentQuestion, picked, speakScore])

  const recordAnswer = useCallback((correct) => {
    if (!currentQuestion || answerLockedRef.current) return
    answerLockedRef.current = true
    setChecked(true)
    if (countsForMastery(currentQuestion)) {
      const key = tallyKey(currentQuestion)
      setSessionResults((r) => tally(r, key, correct))
      setRoundResults((r) => tally(r, key, correct))
      const dim = currentQuestion.mastery_dimension
      if (dim) setDimensionResults((d) => tally(d, dim, correct))
    }
    setAnsweredKeys((prev) => new Set([...prev, questionKey(currentQuestion)]))
  }, [currentQuestion])

  const handleMatchComplete = useCallback((correct) => {
    recordAnswer(correct)
  }, [recordAnswer])

  const check = useCallback(() => {
    recordAnswer(getCurrentCorrect())
  }, [getCurrentCorrect, recordAnswer])

  const handleChoiceSelect = useCallback((choice) => {
    if (!currentQuestion || checked) return
    setPicked(choice)
    recordAnswer(getCurrentCorrect(choice))
  }, [checked, currentQuestion, getCurrentCorrect, recordAnswer])

  const advance = () => {
    setChecked(false)
    setPicked(null)
    setSpeakScore(null)
    answerLockedRef.current = false
    if (questionIndex + 1 < roundQuestions.length) {
      setQuestionIndex((i) => i + 1)
      return
    }

    const roundCorrect = Object.values(roundResults).reduce((sum, r) => sum + r.correct, 0)
    const roundTotal = Object.values(roundResults).reduce((sum, r) => sum + r.total, 0)
    const stats = [...roundStats, { round: roundIndex, correct: roundCorrect, total: roundTotal }]
    setRoundStats(stats)
    const finalReport = buildReport({ sessionResults, roundStats: stats, exercises, dimensionResults })
    setReport(finalReport)
    setPhase('report')
  }

  if (loadError) {
    return (
      <div className="il-wrap">
        <div className="alert alert-warn"><span>Warning</span><span>{loadError}</span></div>
      </div>
    )
  }

  if (!exercises || phase === 'loading') {
    return (
      <div className="il-wrap il-building">
        <div className="loading-spinner" />
        <p>Building your mastery session...</p>
        <span>Writing example sentences, choices, and checks</span>
      </div>
    )
  }

  if (!exercises.length) {
    return (
      <div className="il-wrap">
        <p style={{ color: 'var(--text-muted)' }}>No exercises available.</p>
      </div>
    )
  }

  return (
    <div className="il-wrap il-mastery-shell">
      <div className="il-session-head">
        <div>
          <div className="il-session-kicker">
            {SHAPE_LABELS[lessonShape] || 'Mastery session'}
            {shapeReason && <span className="il-shape-reason" title={shapeReason}> · {shapeReason}</span>}
          </div>
          <div className="il-session-title">
            {sessionTitle}
          </div>
          <div className="il-session-subtitle">
            {learnSteps.length} study card{learnSteps.length === 1 ? '' : 's'} · {scoredSteps.length || QUESTIONS_PER_ROUND} practice check{(scoredSteps.length || QUESTIONS_PER_ROUND) === 1 ? '' : 's'}
          </div>
        </div>
        <div className="il-session-metric">
          <span>{phase === 'report' ? 'Goal' : 'Step'}</span>
          <strong>{sessionMetric}</strong>
        </div>
      </div>

      <div className="il-stage-rail" aria-label="Lesson progress">
        <div className={`il-stage ${stageState(phase, 'study')}`}>
          <span>Study</span>
          <strong>{learnSteps.length || 0}</strong>
        </div>
        <div className={`il-stage ${stageState(phase, 'quiz')}`}>
          <span>Practice</span>
          <strong>{QUESTIONS_PER_ROUND}</strong>
        </div>
        <div className={`il-stage ${stageState(phase, 'report')}`}>
          <span>Report</span>
          <strong>{PASS_SCORE}%</strong>
        </div>
      </div>

      {phase === 'study' && currentStudy && (
        <>
          <div className="il-topbar">
            <div className="il-progress" aria-label="Study progress"><div className="il-progress-fill" style={{ width: `${studyProgress}%` }} /></div>
            <div className="il-topbar-tag">{studyProgress}%</div>
          </div>
          <AnimatePresence initial={false}>
            <motion.div key={studyIndex} className="il-step" initial={{ opacity: 0, x: 12 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -8 }} transition={{ duration: 0.12, ease: [0.22, 1, 0.36, 1] }}>
              <StepView current={currentStudy} />
            </motion.div>
          </AnimatePresence>
          <div className="il-actions">
            <button
              className="btn btn-primary il-cta"
              onClick={() => {
                if (studyIndex + 1 < learnSteps.length) setStudyIndex((i) => i + 1)
                else startQuiz()
              }}
            >
              {studyIndex + 1 < learnSteps.length ? 'Next word ->' : 'Start 10-question quiz ->'}
            </button>
          </div>
        </>
      )}

      {phase === 'quiz' && currentQuestion && (
        <>
          <div className="il-topbar">
            <div className="il-progress"><div className="il-progress-fill" style={{ width: `${quizProgress}%` }} /></div>
            <div className="il-topbar-tag">{questionIndex + 1}/{roundQuestions.length || QUESTIONS_PER_ROUND}</div>
          </div>
          <AnimatePresence initial={false}>
            <motion.div key={`${roundIndex}-${questionIndex}`} className="il-step" initial={{ opacity: 0, x: 12 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -8 }} transition={{ duration: 0.12, ease: [0.22, 1, 0.36, 1] }}>
              <StepView
                current={currentQuestion}
                picked={picked}
                checked={checked}
                onChoiceSelect={handleChoiceSelect}
                speakScore={speakScore}
                setSpeakScore={setSpeakScore}
                setPicked={setPicked}
                onMatchComplete={handleMatchComplete}
              />
            </motion.div>
          </AnimatePresence>
          <Feedback current={currentQuestion} checked={checked} picked={picked} speakScore={speakScore} />
          <div className="il-actions">
            {!checked && CHECK_TYPES.has(currentQuestion.type) ? (
              <button className="btn btn-primary il-cta" onClick={check} disabled={!canCheck}>Check</button>
            ) : checked ? (
              <button className="btn btn-primary il-cta" onClick={advance}>
                {questionIndex + 1 >= roundQuestions.length ? 'Analyze performance ->' : 'Continue ->'}
              </button>
            ) : null}
          </div>
        </>
      )}

      {phase === 'report' && report && (
        <MasteryReport
          report={report}
          completing={completing}
          onMore={startMoreQuestions}
          onFinish={finishMastered}
        />
      )}
    </div>
  )
}

function HearInline({ text, label = 'Hear' }) {
  const [busy, setBusy] = useState(false)
  return (
    <button
      className="il-hear"
      onClick={async (e) => {
        // Stop the tap from bubbling to the surrounding choice button (which
        // would select that answer just because the learner wanted to hear it).
        e.stopPropagation()
        setBusy(true)
        try { await playReference({ text, purpose: 'reference' }) } catch { /* optional */ } finally { setBusy(false) }
      }}
      disabled={busy}
      title="Hear it"
    >{busy ? '...' : label}</button>
  )
}

// Memoized so tapping/hovering one option never re-renders its siblings or the
// whole lesson shell. `onSelect` is a stable useCallback from the parent.
const ChoiceButton = memo(function ChoiceButton({ choice, answer, picked, checked, showHear, onSelect }) {
  const isAnswer = String(choice).trim() === String(answer).trim()
  const isPicked = picked === choice
  let cls = 'il-choice'
  if (checked && isAnswer) cls += ' correct'
  else if (checked && isPicked && !isAnswer) cls += ' wrong'
  else if (isPicked) cls += ' picked'
  if (showHear) {
    return (
      <div className="il-choice-row">
        <button className={`${cls} il-choice-main`} disabled={checked} onClick={() => onSelect(choice)}>
          <span>{choice}</span>
        </button>
        <HearInline text={choice} />
      </div>
    )
  }
  return (
    <button className={cls} disabled={checked} onClick={() => onSelect(choice)}>
      <span>{choice}</span>
    </button>
  )
})

function SpeakStep({ greek, ipa, score, setScore, shadow = false }) {
  const { isRecording, duration, startRecording, stopRecording } = useAudio()
  const [analyzing, setAnalyzing] = useState(false)
  const toggle = async () => {
    if (isRecording) {
      const blob = await stopRecording()
      if (!blob) return
      setAnalyzing(true)
      try {
        const res = await api.analyzePronunciation(blob, greek, ipa || '', 'learn')
        setScore(res.score ?? 0)
      } catch {
        setScore(0)
      } finally {
        setAnalyzing(false)
      }
    } else {
      setScore(null)
      await startRecording()
      // Shadowing = speak *along* with the audio: play the reference as you record.
      if (shadow) playReference({ text: greek, purpose: 'reference' }).catch(() => {})
    }
  }
  return (
    <div className="il-quiz">
      <div className="il-quiz-q">{shadow ? 'Shadow the line — speak along as it plays' : 'Say it out loud'}</div>
      <div className="il-quiz-prompt">{greek} <HearInline text={greek} /></div>
      <div className="il-speak-row">
        <button className={`btn btn-sm ${isRecording ? 'btn-secondary' : 'btn-aegean'}`} onClick={toggle} disabled={analyzing}>
          {analyzing ? 'Scoring...' : isRecording ? `Stop (${duration}s)` : shadow ? 'Shadow' : 'Record'}
        </button>
        {score != null && <span className="media-item-score">{Math.round(score)}%</span>}
      </div>
    </div>
  )
}

function DictationStep({ current, picked, checked, setPicked }) {
  // Audio-first: play once on mount so "type what you hear" is honest.
  useEffect(() => {
    if (current.greek) playReference({ text: current.greek, purpose: 'reference' }).catch(() => {})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [current.greek])
  return (
    <div className="il-quiz">
      <div className="il-quiz-q">Type what you hear</div>
      <div className="il-speak-row">
        <HearInline text={current.greek} label="Play again" />
        {current.english && <span className="il-quiz-hint">({current.english})</span>}
      </div>
      <input
        className="input-field il-dictation"
        autoFocus
        value={picked || ''}
        disabled={checked}
        onChange={(e) => setPicked(e.target.value)}
        placeholder="Type the Greek you heard…"
      />
    </div>
  )
}

function ListeningComprehensionStep({ current, picked, checked, onChoiceSelect }) {
  useEffect(() => {
    if (current.greek) playReference({ text: current.greek, purpose: 'reference' }).catch(() => {})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [current.greek])
  return (
    <div className="il-quiz">
      <div className="il-quiz-q">Listen, then choose meaning</div>
      <div className="il-picture">
        <span className="il-picture-cue" aria-hidden="true">🔊</span>
        <HearInline text={current.greek} label="Play again" />
      </div>
      <div className="il-quiz-prompt"><span>{current.prompt || 'What did you hear?'}</span></div>
      <div className="il-choices">
        {(current.choices || []).map((choice) => (
          <ChoiceButton key={choice} choice={choice} answer={current.answer} picked={picked} checked={checked} showHear={false} onSelect={onChoiceSelect} />
        ))}
      </div>
    </div>
  )
}

const StepView = memo(function StepView({ current, picked, checked, onChoiceSelect, speakScore, setSpeakScore, setPicked, onMatchComplete }) {
  if (current.type === 'learn' && current.story) {
    const meaning = meaningFor(current)
    return (
      <div className="il-story">
        <div className="il-learn-eyebrow"><span>Read for meaning</span> {current.level && <span className="media-level lv-a1">{current.level}</span>}</div>
        <div className="il-story-panel">
          <div className="il-story-el">{current.greek} <HearInline text={current.greek} label="Hear" /></div>
          {meaning && <div className="il-story-en">{meaning}</div>}
        </div>
        {current.note && <div className="il-note">{current.note}</div>}
      </div>
    )
  }
  if (current.type === 'learn') {
    const meaning = meaningFor(current)
    const pronunciation = firstText(current.ipa && `/${current.ipa}/`, current.transliteration)
    return (
      <div className="il-learn">
        <div className="il-learn-panel">
          <div className="il-learn-wordblock">
            <div className="il-learn-eyebrow"><span>New word</span> {current.level && <span className="media-level lv-a1">{current.level}</span>}</div>
            <div className="il-learn-word"><span>{current.greek}</span> <HearInline text={current.greek} /></div>
            {(pronunciation || current.pos) && (
              <div className="il-pron-row">
                {pronunciation && <span>{pronunciation}</span>}
                {current.pos && <em className="il-pos">{current.pos}</em>}
              </div>
            )}
          </div>
          {meaning && (
            <div className="il-meaning-panel">
              <div className="il-panel-label">Meaning</div>
              <div className="il-learn-en">{meaning}</div>
            </div>
          )}
        </div>
        {current.example_el && (
          <div className="il-example">
            <div className="il-panel-label">In context</div>
            <div className="il-example-el">{current.example_el} <HearInline text={current.example_el} /></div>
            {current.example_en && <div className="il-example-en">{current.example_en}</div>}
          </div>
        )}
        {current.note && <div className="il-note">{current.note}</div>}
      </div>
    )
  }
  if (current.type === 'speak') {
    return <SpeakStep greek={current.greek} ipa={current.ipa} score={speakScore} setScore={setSpeakScore} />
  }
  if (current.type === 'shadow') {
    return <SpeakStep greek={current.greek} ipa={current.ipa} score={speakScore} setScore={setSpeakScore} shadow />
  }
  if (current.type === 'dictation') {
    return <DictationStep current={current} picked={picked} checked={checked} setPicked={setPicked} />
  }
  if (current.type === 'listening_comprehension') {
    return <ListeningComprehensionStep current={current} picked={picked} checked={checked} onChoiceSelect={onChoiceSelect} />
  }
  if (current.type === 'match_pairs') {
    return <MatchPairs pairs={current.pairs || []} onComplete={onMatchComplete} />
  }
  if (current.type === 'picture_choice') {
    return (
      <div className="il-quiz">
        <div className="il-quiz-q">Pick the Greek word</div>
        <div className="il-picture">
          <span className="il-picture-cue" aria-hidden="true">{current.image || '🔊'}</span>
          <HearInline text={current.greek} label="Hear" />
        </div>
        <div className="il-choices">
          {(current.choices || []).map((choice) => (
            <ChoiceButton key={choice} choice={choice} answer={current.answer} picked={picked} checked={checked} showHear onSelect={onChoiceSelect} />
          ))}
        </div>
      </div>
    )
  }
  if (current.type === 'dialogue_cloze') {
    return (
      <div className="il-quiz">
        <div className="il-quiz-q">Complete the reply</div>
        <div className="il-dialogue">
          {(current.turns || []).map((t, i) => (
            <div key={i} className="il-dialogue-turn"><strong>{t.speaker}:</strong> <span>{t.text}</span></div>
          ))}
        </div>
        {current.prompt_en && <div className="il-quiz-hint">You're saying: “{current.prompt_en}”</div>}
        <div className="il-choices">
          {(current.choices || []).map((choice) => (
            <ChoiceButton key={choice} choice={choice} answer={current.answer} picked={picked} checked={checked} showHear onSelect={onChoiceSelect} />
          ))}
        </div>
      </div>
    )
  }
  if (current.type === 'comprehension') {
    return (
      <div className="il-quiz">
        <div className="il-quiz-q">{current.modality === 'listen' ? 'Listen, then answer' : 'Read, then answer'}</div>
        <div className="il-comprehension">
          <div className="il-story-el">{current.passage_el} <HearInline text={current.passage_el} label="Hear" /></div>
          {current.passage_en && <div className="il-story-en">{current.passage_en}</div>}
        </div>
        <div className="il-quiz-prompt"><span>{current.prompt}</span></div>
        <div className="il-choices">
          {(current.choices || []).map((choice) => (
            <ChoiceButton key={choice} choice={choice} answer={current.answer} picked={picked} checked={checked} showHear={false} onSelect={onChoiceSelect} />
          ))}
        </div>
      </div>
    )
  }

  const prompts = {
    choose_meaning: 'What does this mean?',
    choose_word: 'Pick the Greek word',
    fill_blank: 'Complete the sentence',
    recall: 'Say this word aloud',
  }
  return (
    <div className="il-quiz">
      <div className="il-quiz-q">{prompts[current.type] || 'Choose the answer'}</div>
      <div className="il-quiz-prompt">
        <span>{current.prompt} {current.greek && current.type === 'choose_meaning' && <HearInline text={current.greek} />}</span>
      </div>
      {current.type === 'fill_blank' && current.prompt_en && <div className="il-quiz-hint">{current.prompt_en}</div>}

      {current.type === 'warmup_recognition' ? (
        <div className="il-choices">
          {(current.choices || [current.answer || 'Got it']).map((choice) => (
            <ChoiceButton
              key={choice}
              choice={choice}
              answer={choice}
              picked={picked}
              checked={checked}
              showHear={false}
              onSelect={onChoiceSelect}
            />
          ))}
        </div>
      ) : current.type === 'recall' ? (
        <div className="il-recall">
          <HearInline text={current.greek} label="Hear it" />
          <p>{current.english}</p>
        </div>
      ) : (
        <div className="il-choices">
          {(current.choices || []).map((choice) => (
            <ChoiceButton
              key={choice}
              choice={choice}
              answer={current.answer}
              picked={picked}
              checked={checked}
              showHear={current.type === 'choose_word' || current.type === 'fill_blank'}
              onSelect={onChoiceSelect}
            />
          ))}
        </div>
      )}
    </div>
  )
})

function Feedback({ current, checked, picked, speakScore }) {
  if (!checked) return null
  const isSpoken = current.type === 'speak' || current.type === 'shadow'
  if (current.type === 'match_pairs') {
    return <div className="il-feedback ok"><span>Pairs matched. Nice — keep going.</span></div>
  }
  let correct
  let detail = ''
  if (isSpoken) {
    correct = (speakScore ?? 0) >= SPEAK_PASS
    detail = `${Math.round(speakScore ?? 0)}%`
  } else if (current.type === 'warmup_recognition' || current.type === 'recall') {
    correct = true
  } else if (current.type === 'dictation') {
    correct = dictationCorrect(picked, current.answer, current.variants)
  } else {
    correct = String(picked).trim() === String(current.answer).trim()
  }
  return (
    <div className={`il-feedback ${correct ? 'ok' : 'no'}`}>
      {current.coached && isSpoken
        ? <span>Coached pronunciation: {detail}. Use the feedback, then keep going.</span>
        : current.feedback && correct
          ? <span>{current.feedback}</span>
          : current.type === 'recall'
        ? <span>Nice. Keep connecting the sound to the meaning.</span>
        : correct
          ? <span>{isSpoken ? `Well said: ${detail}` : 'Correct.'}</span>
          : isSpoken
            ? <span>Keep practicing: {detail}. Hear it again, then retry in the next round.</span>
            : <span>Answer: <strong>{current.answer}</strong></span>}
    </div>
  )
}

function MasteryReport({ report, completing, onMore, onFinish }) {
  return (
    <motion.div className="il-report" initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.22 }}>
      <div className={`il-report-score ${report.mastered ? 'mastered' : 'practice'}`}>
        <div className="il-report-number">{report.score}%</div>
        <div>
          <div className="il-report-title">{report.mastered ? 'Mastery reached' : 'More practice needed'}</div>
          <p>{report.correct} of {report.total} checks correct across {report.rounds} round{report.rounds === 1 ? '' : 's'}.</p>
        </div>
      </div>

      {report.dimensions && Object.keys(report.dimensions).length > 0 && (
        <div className="il-dimensions">
          {Object.entries(report.dimensions).map(([dim, r]) => (
            <span className="il-dim-chip" key={dim}>{dim.replace('_mastery', '').replace('_', ' ')} {r.score}%</span>
          ))}
        </div>
      )}

      <div className="il-report-grid">
        {report.wordRows.map((w) => (
          <div className={`il-report-word ${w.mastered ? 'ok' : 'weak'}`} key={w.greek}>
            <div>
              <strong>{w.greek}</strong>
              {w.english && <span>{w.english}</span>}
            </div>
            <em>{w.score}%</em>
          </div>
        ))}
      </div>

      {!report.mastered && (
        <div className="il-remedy">
          <strong>Next round focus</strong>
          <span>{report.weakWords.map((w) => w.greek).slice(0, 5).join(', ') || 'the weak question types'}</span>
        </div>
      )}

      <div className="il-actions">
        {report.mastered ? (
          <button className="btn btn-primary il-cta" onClick={onFinish} disabled={completing}>
            {completing ? 'Saving...' : 'Save mastery'}
          </button>
        ) : (
          <button className="btn btn-primary il-cta" onClick={onMore}>
            More questions
          </button>
        )}
      </div>
    </motion.div>
  )
}
