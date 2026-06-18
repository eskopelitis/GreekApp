import { useState } from 'react'
import { useApp } from '../store'
import PlayButton from '../components/PlayButton'
import { usePlayback } from '../hooks/usePlayback'

export function LetterModal({ letter, onClose }) {
  const playback = usePlayback()

  return (
    <div style={{
      position: 'fixed', inset: 0, zIndex: 200,
      background: 'rgba(0,0,0,0.4)', backdropFilter: 'blur(8px)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '1rem'
    }} onClick={onClose}>
      <div className="card" style={{ maxWidth: '480px', width: '100%', padding: '2.5rem', position: 'relative' }} onClick={e => e.stopPropagation()}>
        <button className="btn btn-ghost btn-sm" onClick={onClose} style={{ position: 'absolute', top: '1rem', right: '1rem' }}>✕</button>

        {/* Large letter display */}
        <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
          <div style={{ fontFamily: 'var(--font-display)', fontSize: '5rem', color: 'var(--aegean)', lineHeight: 1 }}>
            {letter.letter}
          </div>
          <div style={{ fontFamily: 'var(--font-heading)', fontSize: '0.9rem', letterSpacing: '0.2em', textTransform: 'uppercase', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            {letter.name}
          </div>
          {/* Speaks the Greek letter glyph (its sound) — NOT the English name label. */}
          <div style={{ marginTop: '0.75rem' }}>
            <PlayButton
              playback={playback}
              text={letter.letter}
              itemId={`alpha-sound:${letter.name}`}
              kind="alphabet"
              sourcePage="alphabet"
              title={`Hear the sound of ${letter.letter}`}
              label="♪ Hear the sound"
            />
          </div>
        </div>

        {/* IPA */}
        <div style={{ display: 'flex', justifyContent: 'center', gap: '2rem', marginBottom: '1.5rem' }}>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: 'var(--text-muted)', letterSpacing: '0.12em', textTransform: 'uppercase', marginBottom: '0.25rem' }}>IPA</div>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.4rem', color: 'var(--aegean-bright)' }}>/{letter.ipa}/</div>
          </div>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: 'var(--text-muted)', letterSpacing: '0.12em', textTransform: 'uppercase', marginBottom: '0.25rem' }}>Romanized</div>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.4rem', color: 'var(--gold)' }}>{letter.romanized}</div>
          </div>
        </div>

        {/* Description */}
        <div style={{ fontFamily: 'var(--font-body)', fontSize: '1rem', color: 'var(--text-primary)', lineHeight: 1.7, marginBottom: '1.5rem', padding: '1rem', background: 'var(--bg-overlay)', borderRadius: '8px' }}>
          {letter.description}
        </div>

        {/* Example word — speaks the Greek example word (not its English meaning). */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.75rem 1rem', background: 'var(--aegean-glow)', border: '1px solid rgba(94,92,230,0.2)', borderRadius: '8px' }}>
          <div>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: 'var(--aegean)', letterSpacing: '0.12em', textTransform: 'uppercase', marginBottom: '0.2rem' }}>Example</div>
            <span style={{ fontFamily: 'var(--font-display)', fontSize: '1.3rem', color: 'var(--text-primary)', marginRight: '0.5rem' }}>{letter.example_word}</span>
            <span style={{ fontFamily: 'var(--font-body)', fontSize: '0.9rem', color: 'var(--text-secondary)', fontStyle: 'italic' }}>— {letter.example_meaning}</span>
          </div>
          <PlayButton
            playback={playback}
            text={letter.example_word}
            itemId={`alpha-word:${letter.name}`}
            kind="word"
            sourcePage="alphabet"
            title={`Hear ${letter.example_word}`}
            label="♪"
            loadingLabel="…"
            playingLabel="♪"
          />
        </div>
      </div>
    </div>
  )
}

export default function Alphabet() {
  const { state } = useApp()
  const { alphabet } = state
  const [selected, setSelected] = useState(null)
  const [filter, setFilter] = useState('all') // 'all' | 'vowels' | 'consonants'

  const VOWEL_NAMES = ['Alpha', 'Epsilon', 'Eta', 'Iota', 'Omicron', 'Upsilon', 'Omega']
  const filtered = alphabet.filter(l =>
    filter === 'all' ? true :
    filter === 'vowels' ? VOWEL_NAMES.includes(l.name) :
    !VOWEL_NAMES.includes(l.name)
  )

  return (
    <div>
      <div className="anim-fade">
        <div className="page-title">The Alphabet</div>
        <p className="page-subtitle">Αλφάβητο — 24 letters, each with IPA and pronunciation guide</p>
      </div>

      {/* Filter */}
      <div className="anim-fade anim-delay-1" style={{ display: 'flex', gap: '0.4rem', marginBottom: '1.5rem' }}>
        {['all', 'vowels', 'consonants'].map(f => (
          <button key={f} className={`category-pill${filter === f ? ' selected' : ''}`} onClick={() => setFilter(f)}>
            {f}
          </button>
        ))}
        <div style={{ marginLeft: 'auto', fontFamily: 'var(--font-mono)', fontSize: '0.65rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center' }}>
          {filtered.length} letters
        </div>
      </div>

      {/* Key fact */}
      <div className="alert alert-info anim-fade anim-delay-1" style={{ marginBottom: '1.5rem' }}>
        <span>💡</span>
        <span style={{ fontFamily: 'var(--font-body)', fontStyle: 'italic' }}>
          Modern Greek has only <strong>5 vowel sounds</strong>: /a/, /e/, /i/, /o/, /u/ — despite having 7 vowel letters. Many letters share the same sound.
        </span>
      </div>

      <div className="alphabet-grid anim-fade anim-delay-2">
        {filtered.map(letter => (
          <div key={letter.name} className="letter-card" onClick={() => setSelected(letter)}>
            <div className="letter-display">{letter.letter}</div>
            <div className="letter-name">{letter.name}</div>
            <div className="letter-ipa">/{letter.ipa}/</div>
            <div style={{ fontFamily: 'var(--font-display)', fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.35rem', letterSpacing: '0.05em' }}>
              {letter.example_word}
            </div>
          </div>
        ))}
      </div>

      {/* IPA vowel map */}
      <div className="card" style={{ marginTop: '2rem' }}>
        <div className="section-title">Modern Greek Vowel Mergers</div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
          {[
            { letters: 'Η η, Ι ι, Υ υ, ΕΙ ει, ΟΙ οι, ΥΙ υι', ipa: '/i/', note: 'all → "ee" as in see' },
            { letters: 'Ε ε, ΑΙ αι', ipa: '/e/', note: '"e" as in bed' },
            { letters: 'Α α', ipa: '/a/', note: '"a" as in father' },
            { letters: 'Ο ο, Ω ω', ipa: '/o/', note: '"o" as in more' },
            { letters: 'ΟΥ ου', ipa: '/u/', note: '"u" as in moon' },
          ].map(item => (
            <div key={item.ipa} style={{ background: 'var(--bg-overlay)', borderRadius: '8px', padding: '0.75rem 1rem', border: '1px solid var(--border-subtle)', minWidth: '180px' }}>
              <div style={{ fontFamily: 'var(--font-display)', fontSize: '0.85rem', color: 'var(--text-primary)', marginBottom: '0.25rem' }}>{item.letters}</div>
              <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', color: 'var(--aegean-bright)', marginBottom: '0.25rem' }}>{item.ipa}</div>
              <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.75rem', fontStyle: 'italic', color: 'var(--text-muted)' }}>{item.note}</div>
            </div>
          ))}
        </div>
      </div>

      {selected && <LetterModal letter={selected} onClose={() => setSelected(null)} />}
    </div>
  )
}
