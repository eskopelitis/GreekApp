import PlayButton from './PlayButton'

const SCORE_ACTIONS = [
  { score: 0, label: 'Again', tone: 'danger' },
  { score: 50, label: 'Hard', tone: 'warn' },
  { score: 75, label: 'Good', tone: 'steady' },
  { score: 100, label: 'Easy', tone: 'success' },
]

export default function VocabularyPracticeCard({
  word,
  revealed,
  phase = 'idle',
  onReveal,
  onScore,
  playback,
}) {
  if (!word) return null

  const { greek, transliteration, ipa, english, audio_note, difficulty = 1 } = word
  const exiting = phase === 'exiting'

  return (
    <section
      className={`practice-card${revealed ? ' is-revealed' : ''}${exiting ? ' is-exiting' : ''}`}
      data-testid="vocab-practice-card"
      aria-live="polite"
    >
      <div className="practice-card-top">
        <div className="practice-difficulty" aria-label={`Difficulty ${difficulty} of 3`}>
          {Array.from({ length: 3 }, (_, i) => (
            <span key={i} className={i < difficulty ? 'filled' : ''} />
          ))}
        </div>
        <PlayButton
          playback={playback}
          text={greek}
          itemId={`vocab:${greek}`}
          kind="word"
          sourcePage="vocabulary-practice"
          className="practice-audio-btn"
          label="Hear"
          loadingLabel="Loading"
          playingLabel="Playing"
          title={`Hear ${greek}`}
          stopPropagation={false}
        />
      </div>

      <button
        type="button"
        className="practice-word-pane"
        onClick={onReveal}
        disabled={revealed || exiting}
        aria-expanded={revealed}
      >
        <span className="practice-greek">{greek}</span>
        {transliteration && <span className="practice-translit">{transliteration}</span>}
        {ipa && <span className="practice-ipa">/{ipa}/</span>}
      </button>

      <div className="practice-answer" aria-hidden={!revealed}>
        <span className="practice-answer-label">Meaning</span>
        <strong>{english}</strong>
        {audio_note && <small>{audio_note}</small>}
      </div>

      <div className="practice-actions">
        {!revealed ? (
          <button type="button" className="btn btn-primary btn-sm" onClick={onReveal} disabled={exiting}>
            Reveal
          </button>
        ) : (
          SCORE_ACTIONS.map(action => (
            <button
              key={action.score}
              type="button"
              className={`practice-score-btn tone-${action.tone}`}
              onClick={() => onScore?.(action.score)}
              disabled={exiting}
            >
              {action.label}
            </button>
          ))
        )}
      </div>
    </section>
  )
}
