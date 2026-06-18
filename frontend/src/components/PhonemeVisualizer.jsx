export default function PhonemeVisualizer({ userPhonemes = [], refPhonemes = [], alignment = [] }) {
  if (!userPhonemes.length && !refPhonemes.length) return null

  // If we have alignment data, use it for color-coded comparison
  if (alignment.length > 0) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {/* Reference row */}
        <div>
          <div style={{ fontSize: '0.6rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: '0.4rem' }}>
            Target
          </div>
          <div className="phoneme-row">
            {alignment.map((pair, i) => (
              <span
                key={i}
                className={`phoneme-token ${
                  pair.ref === null ? 'extra' :
                  pair.user === null ? 'missing' :
                  pair.user === pair.ref ? 'correct' : 'missing'
                }`}
                title={pair.ref ? `Target: /${pair.ref}/` : 'No reference'}
              >
                {pair.ref || '—'}
              </span>
            ))}
          </div>
        </div>

        {/* User row */}
        <div>
          <div style={{ fontSize: '0.6rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: '0.4rem' }}>
            You said
          </div>
          <div className="phoneme-row">
            {alignment.map((pair, i) => (
              <span
                key={i}
                className={`phoneme-token ${
                  pair.user === null ? 'missing' :
                  pair.ref === null ? 'wrong' :
                  pair.user === pair.ref ? 'correct' : 'wrong'
                }`}
                title={pair.user ? `You: /${pair.user}/` : 'Not produced'}
              >
                {pair.user || '·'}
              </span>
            ))}
          </div>
        </div>
      </div>
    )
  }

  // Simple side-by-side display (before analysis or when no alignment)
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
      {refPhonemes.length > 0 && (
        <div>
          <div style={{ fontSize: '0.6rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: '0.4rem' }}>
            Target Phonemes
          </div>
          <div className="phoneme-row">
            {refPhonemes.map((p, i) => (
              <span key={i} className="phoneme-token neutral">{p}</span>
            ))}
          </div>
        </div>
      )}
      {userPhonemes.length > 0 && (
        <div>
          <div style={{ fontSize: '0.6rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: '0.4rem' }}>
            Your Phonemes
          </div>
          <div className="phoneme-row">
            {userPhonemes.map((p, i) => (
              <span key={i} className="phoneme-token user">{p}</span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
