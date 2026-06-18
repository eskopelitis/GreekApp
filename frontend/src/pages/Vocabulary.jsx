import { useState, useEffect, useRef } from 'react'
import { useApp } from '../store'
import VocabularyPracticeCard from '../components/VocabularyPracticeCard'
import PlayButton from '../components/PlayButton'
import { usePlayback } from '../hooks/usePlayback'
import api from '../api'

const CATS = [
  { key: 'greetings', label: 'Greetings', icon: '☉' },
  { key: 'numbers',   label: 'Numbers',   icon: '⑩' },
  { key: 'food',      label: 'Food',      icon: '⌘' },
  { key: 'family',    label: 'Family',    icon: '◎' },
  { key: 'colors',    label: 'Colors',    icon: '◈' },
  { key: 'verbs',     label: 'Verbs',     icon: '▷' },
  { key: 'travel',    label: 'Travel',    icon: '◉' },
  { key: 'body',      label: 'Body',      icon: '⊙' },
  { key: 'adjectives',label: 'Adjectives',icon: '⟐' },
]

export default function Vocabulary() {
  const { state } = useApp()
  const { vocabulary } = state

  const [cat, setCat]     = useState('greetings')
  const [mode, setMode]   = useState('flashcard') // 'flashcard' | 'list' | 'review'
  const [idx, setIdx]     = useState(0)
  const [dueWords, setDueWords] = useState([])
  const [sessionStats, setSessionStats] = useState({ correct: 0, total: 0 })
  const [done, setDone]   = useState(false)
  const [curriculumReview, setCurriculumReview] = useState(null)
  const [revealed, setRevealed] = useState(false)
  const [advancePhase, setAdvancePhase] = useState('idle')
  const advanceTimerRef = useRef(null)
  const playback = usePlayback()

  const words = vocabulary[cat] || []
  const catInfo = CATS.find(c => c.key === cat)

  useEffect(() => {
    api.dueWords().then(setDueWords).catch(() => {})
  }, [])

  useEffect(() => () => {
    if (advanceTimerRef.current) clearTimeout(advanceTimerRef.current)
  }, [])

  const persistScore = async (word, score) => {
    const greek = word.word || word.greek || ''
    const english = word.english || word.meaning || ''
    if (!greek) return

    try {
      await api.recordPractice({ word: greek, score, category: cat })
    } catch {}

    const conceptTag = `a1.vocabulary.${cat}`
    try {
      await api.recordCurriculumAttempt({
        greek,
        english,
        concept_tag: conceptTag,
        concept_title: catInfo?.label || cat,
        level: 'A1',
        section_key: 'vocabulary',
        skill_type: 'vocabulary',
        user_answer: String(score),
        correct_answer: greek,
        score,
        ai_feedback: score >= 75 ? 'Vocabulary recall is improving.' : 'Vocabulary recall needs review.',
        mastered: score >= 85,
      })
      if (score < 75) {
        const review = await api.getRemediation({
          concept_tag: conceptTag,
          section_key: 'vocabulary',
          recent_mistake: `${greek}: ${score}%`,
        })
        setCurriculumReview(review)
      } else if (curriculumReview) {
        setCurriculumReview(null)
      }
    } catch {}
  }

  const handleScore = (score) => {
    if (advancePhase === 'exiting') return
    const word = mode === 'review' ? dueWords[idx] : words[idx]
    if (!word) return

    setSessionStats(s => ({
      correct: s.correct + (score >= 75 ? 1 : 0),
      total: s.total + 1,
    }))

    persistScore(word, score)

    const list = mode === 'review' ? dueWords : words
    setAdvancePhase('exiting')
    if (advanceTimerRef.current) clearTimeout(advanceTimerRef.current)
    advanceTimerRef.current = setTimeout(() => {
      setRevealed(false)
      setAdvancePhase('idle')
      if (idx + 1 >= list.length) {
        setDone(true)
      } else {
        setIdx(i => i + 1)
      }
    }, 130)
  }

  const resetSession = () => {
    if (advanceTimerRef.current) clearTimeout(advanceTimerRef.current)
    setIdx(0)
    setDone(false)
    setRevealed(false)
    setAdvancePhase('idle')
    setSessionStats({ correct: 0, total: 0 })
    setCurriculumReview(null)
  }

  const activeWords = mode === 'review' ? dueWords : words
  const currentWord = activeWords[idx]

  return (
    <div>
      <div className="anim-fade">
        <div className="page-title">Vocabulary</div>
        <p className="page-subtitle">Λέξεις — Spaced repetition with real phoneme IPA</p>
      </div>

      {/* Mode tabs */}
      <div className="tabs anim-fade anim-delay-1">
        <button className={`tab-btn${mode === 'flashcard' ? ' active' : ''}`} onClick={() => { setMode('flashcard'); resetSession() }}>
          Flashcards
        </button>
        <button className={`tab-btn${mode === 'review' ? ' active' : ''}`} onClick={() => { setMode('review'); resetSession() }}>
          Due Review {dueWords.length > 0 && `(${dueWords.length})`}
        </button>
        <button className={`tab-btn${mode === 'list' ? ' active' : ''}`} onClick={() => setMode('list')}>
          Word List
        </button>
      </div>

      {/* Category selector (flashcard + list modes) */}
      {mode !== 'review' && (
        <div className="anim-fade anim-delay-1" style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap', marginBottom: '1.5rem' }}>
          {CATS.map(c => (
            <button
              key={c.key}
              className={`category-pill${cat === c.key ? ' selected' : ''}`}
              onClick={() => { setCat(c.key); resetSession() }}
            >
              {c.icon} {c.label}
            </button>
          ))}
        </div>
      )}

      {/* ── Flashcard Mode ── */}
      {(mode === 'flashcard' || mode === 'review') && (
        <div className="anim-fade anim-delay-2">
          {mode === 'review' && dueWords.length === 0 && (
            <div className="card card-success" style={{ textAlign: 'center', padding: '3rem' }}>
              <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>✓</div>
              <div style={{ fontFamily: 'var(--font-heading)', fontSize: '1.1rem', color: 'var(--success)', marginBottom: '0.5rem' }}>
                You're all caught up!
              </div>
              <div style={{ fontFamily: 'var(--font-body)', color: 'var(--text-secondary)' }}>
                No words are due for review right now. Come back later.
              </div>
            </div>
          )}

          {done ? (
            <div className="card card-gold" style={{ textAlign: 'center', padding: '3rem 2rem' }}>
              <div style={{ fontFamily: 'var(--font-display)', fontSize: '3rem', color: 'var(--gold-bright)', marginBottom: '1rem' }}>
                {sessionStats.correct >= sessionStats.total * 0.8 ? '✦' : '◎'}
              </div>
              <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', color: 'var(--gold-bright)', marginBottom: '0.5rem' }}>
                Session Complete
              </div>
              <div style={{ fontFamily: 'var(--font-body)', color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>
                {sessionStats.correct} / {sessionStats.total} correct ({Math.round((sessionStats.correct / sessionStats.total) * 100)}%)
              </div>
              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                <button className="btn btn-secondary" onClick={resetSession}>Practice Again</button>
                <button className="btn btn-primary" onClick={() => { setCat('greetings'); resetSession() }}>New Category</button>
              </div>
            </div>
          ) : currentWord ? (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.65rem', color: 'var(--text-muted)', letterSpacing: '0.1em' }}>
                  {idx + 1} / {activeWords.length}
                </div>
                <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: 'var(--success)' }}>✓ {sessionStats.correct}</span>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: 'var(--text-muted)' }}>/ {sessionStats.total}</span>
                </div>
              </div>

              <div style={{ width: '100%', height: '2px', background: 'var(--bg-overlay)', borderRadius: '1px', marginBottom: '1.5rem', overflow: 'hidden' }}>
                <div style={{ height: '100%', background: 'linear-gradient(90deg, var(--gold-dim), var(--gold))', width: `${((idx) / activeWords.length) * 100}%`, transition: 'width 0.4s var(--ease-silk)' }} />
              </div>

              {curriculumReview?.items?.length > 0 && (
                <div className="card" style={{ marginBottom: '1.25rem' }}>
                  <div className="section-title">Recommended review</div>
                  <div className="remediation-strip" style={{ marginTop: 0, paddingTop: 0, borderTop: 0 }}>
                    {curriculumReview.items.slice(0, 5).map(item => (
                      <div key={item.id} className="remediation-item">
                        <span>{item.prompt}</span>
                        <strong>{item.greek}</strong>
                        <small>{item.english}</small>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <VocabularyPracticeCard
                key={`${mode}:${cat}:${currentWord.word || currentWord.greek}:${idx}`}
                word={currentWord}
                revealed={revealed}
                phase={advancePhase}
                onReveal={() => setRevealed(true)}
                onScore={handleScore}
                playback={playback}
              />
            </div>
          ) : (
            <div className="practice-card vocab-skeleton" role="status" aria-live="polite">
              <div className="practice-card-top">
                <div className="skeleton" style={{ width: 72, height: 8 }} />
                <div className="skeleton" style={{ width: 68, height: 34 }} />
              </div>
              <div className="practice-word-pane" aria-hidden="true">
                <span className="practice-greek" style={{ fontSize: '1.35rem', color: 'var(--text-muted)' }}>
                  Loading vocabulary...
                </span>
              </div>
              <div className="practice-answer" />
              <div className="practice-actions">
                <div className="skeleton" style={{ gridColumn: '1 / -1', height: 42, borderRadius: 8 }} />
              </div>
            </div>
          )}
        </div>
      )}

      {/* ── Word List Mode ── */}
      {mode === 'list' && (
        <div className="anim-fade anim-delay-2">
          <div style={{ marginBottom: '1rem' }}>
            <span className="section-title">{catInfo?.label || cat} — {words.length} words</span>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            {words.map((w, i) => (
              <div key={`${cat}:${w.greek}:${i}`} className="card" style={{ display: 'flex', alignItems: 'center', gap: '1rem', padding: '0.85rem 1.25rem', cursor: 'default' }}>
                <PlayButton
                  playback={playback}
                  text={w.greek}
                  itemId={`vocab:${cat}:${w.greek}`}
                  kind="word"
                  sourcePage="vocabulary-list"
                  title={`Hear ${w.greek}`}
                  label="♪"
                  loadingLabel="…"
                  playingLabel="♪"
                  style={{ flexShrink: 0 }}
                />
                <div style={{ minWidth: '100px' }}>
                  <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.2rem', color: 'var(--text-primary)' }}>{w.greek}</div>
                  <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.8rem', color: 'var(--text-secondary)', fontStyle: 'italic' }}>{w.transliteration}</div>
                </div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: 'var(--aegean)', minWidth: '80px' }}>/{w.ipa}/</div>
                <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.9rem', color: 'var(--text-secondary)', flex: 1 }}>{w.english}</div>
                <div className="difficulty">
                  {Array.from({ length: 3 }, (_, j) => (
                    <span key={j} className={`diff-star ${j < w.difficulty ? 'filled' : 'empty'}`} />
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
