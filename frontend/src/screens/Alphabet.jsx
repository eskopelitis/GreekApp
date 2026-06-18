import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import { useApp } from '../store'
import PlayButton from '../components/kit/PlayButton'

const glyph = (l) => l.upper && l.lower ? `${l.upper}${l.lower}` : (l.letter || l.greek || l.char || '')
const lname = (l) => l.name || l.name_en || l.letter_name || ''
const sound = (l) => l.ipa || l.sound || l.pronunciation || ''
const example = (l) => l.example_word || l.example || l.example_el || ''

export default function Alphabet() {
  const { state } = useApp()
  const [letters, setLetters] = useState(state.alphabet || [])
  const [sel, setSel] = useState(null)

  useEffect(() => {
    if (!letters.length) api.alphabet().then((a) => setLetters(Array.isArray(a) ? a : [])).catch(() => {})
  }, []) // eslint-disable-line

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">Alphabet · Αλφάβητο</div>
          <h1>Twenty-four <span style={{ color: 'var(--terra)' }}>letters</span></h1>
          <p className="sub">The whole Greek alphabet. Tap any letter to hear its name and a word that uses it.</p>
        </div>
      </div>

      {letters.length === 0 ? <div className="spinner" /> : (
        <div className="alphabet-grid">
          {letters.map((l, i) => (
            <motion.button key={i} className="letter" onClick={() => setSel(l)}
              initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: Math.min(i * 0.02, 0.4) }}>
              <span className="big">{glyph(l)}</span>
              <span className="nm">{lname(l)}</span>
            </motion.button>
          ))}
        </div>
      )}

      <AnimatePresence>
        {sel && (
          <motion.div className="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onMouseDown={(ev) => { if (ev.target === ev.currentTarget) setSel(null) }}>
            <motion.div className="sheet" style={{ width: 'min(440px,100%)', textAlign: 'center' }}
              initial={{ y: 16, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 12, opacity: 0 }}>
              <div className="greek" style={{ fontSize: '5rem', lineHeight: 1 }}>{glyph(sel)}</div>
              <div className="headline" style={{ fontSize: '1.4rem', marginTop: 8 }}>{lname(sel)}</div>
              {sound(sel) && <div className="ipa" style={{ marginTop: 6, fontSize: '1.05rem' }}>/{sound(sel)}/</div>}
              {example(sel) && (
                <div className="card" style={{ marginTop: 16, background: 'var(--card-2)' }}>
                  <div className="greek" style={{ fontSize: '1.5rem' }}>{example(sel)}</div>
                  {(sel.example_en || sel.example_meaning) && <div className="muted">{sel.example_en || sel.example_meaning}</div>}
                </div>
              )}
              <div className="row" style={{ justifyContent: 'center', marginTop: 18, gap: '0.6rem' }}>
                <PlayButton text={example(sel) || glyph(sel)} itemId="alpha-sel" label="Hear it" className="btn btn-gold" />
                <button className="btn btn-ghost" onClick={() => setSel(null)}>Close</button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
