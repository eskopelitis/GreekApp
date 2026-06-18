import { useEffect, useMemo, useState } from 'react'
import { playGreekReference } from '../../utils/speech'

/**
 * Fast word ↔ meaning matching (Phase 4). Tap a Greek word, then its meaning.
 * Correct matches lock in; when every pair is matched, `onComplete(correct)`
 * fires once (correct = matched with no mismatches). Routes to vocabulary_mastery.
 */
function shuffle(list) {
  const copy = [...list]
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy
}

export default function MatchPairs({ pairs = [], onComplete }) {
  const greeks = useMemo(() => pairs.map((p, i) => ({ id: i, text: p.greek })), [pairs])
  const englishes = useMemo(() => shuffle(pairs.map((p, i) => ({ id: i, text: p.english }))), [pairs])
  const [selected, setSelected] = useState(null)
  const [matched, setMatched] = useState(() => new Set())
  const [wrongId, setWrongId] = useState(null)
  const [mistakes, setMistakes] = useState(0)
  const [firedDone, setFiredDone] = useState(false)

  const done = matched.size === pairs.length && pairs.length > 0
  useEffect(() => {
    if (done && !firedDone) {
      setFiredDone(true)
      onComplete?.(mistakes === 0)
    }
  }, [done, firedDone, mistakes, onComplete])

  const pickGreek = (id) => {
    if (matched.has(id)) return
    setSelected(id)
    playGreekReference(greeks.find((g) => g.id === id)?.text).catch(() => {})
  }

  const pickEnglish = (id) => {
    if (matched.has(id) || selected == null) return
    if (id === selected) {
      setMatched((m) => new Set([...m, id]))
      setSelected(null)
    } else {
      setMistakes((n) => n + 1)
      setWrongId(id)
      setTimeout(() => setWrongId(null), 320)
      setSelected(null)
    }
  }

  return (
    <div className="il-quiz">
      <div className="il-quiz-q">Match each word to its meaning</div>
      <div className="match-grid">
        <div className="match-col">
          {greeks.map((g) => (
            <button
              key={`g-${g.id}`}
              className={`match-cell el${matched.has(g.id) ? ' matched' : ''}${selected === g.id ? ' picked' : ''}`}
              disabled={matched.has(g.id)}
              onClick={() => pickGreek(g.id)}
            >
              {g.text}
            </button>
          ))}
        </div>
        <div className="match-col">
          {englishes.map((e) => (
            <button
              key={`e-${e.id}`}
              className={`match-cell en${matched.has(e.id) ? ' matched' : ''}${wrongId === e.id ? ' wrong' : ''}`}
              disabled={matched.has(e.id)}
              onClick={() => pickEnglish(e.id)}
            >
              {e.text}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
