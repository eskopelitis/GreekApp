import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ALL_ROUTES } from '../../lib/nav'

export default function CommandPalette({ onClose }) {
  const navigate = useNavigate()
  const [q, setQ] = useState('')
  const [sel, setSel] = useState(0)
  const inputRef = useRef(null)

  useEffect(() => { inputRef.current?.focus() }, [])

  const results = useMemo(() => {
    const term = q.trim().toLowerCase()
    if (!term) return ALL_ROUTES
    return ALL_ROUTES.filter(
      (r) => r.label.toLowerCase().includes(term) || r.greek.toLowerCase().includes(term),
    )
  }, [q])

  useEffect(() => { setSel(0) }, [q])

  const go = (r) => { if (r) { navigate(r.to); onClose() } }

  const onKey = (e) => {
    if (e.key === 'Escape') return onClose()
    if (e.key === 'ArrowDown') { e.preventDefault(); setSel((s) => Math.min(s + 1, results.length - 1)) }
    if (e.key === 'ArrowUp') { e.preventDefault(); setSel((s) => Math.max(s - 1, 0)) }
    if (e.key === 'Enter') { e.preventDefault(); go(results[sel]) }
  }

  return (
    <motion.div
      className="cmd-scrim"
      initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
      transition={{ duration: 0.12 }}
      onMouseDown={(e) => { if (e.target === e.currentTarget) onClose() }}
    >
      <motion.div
        className="cmd"
        initial={{ y: -14, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: -10, opacity: 0 }}
        transition={{ duration: 0.16, ease: [0.22, 1, 0.36, 1] }}
        role="dialog" aria-label="Command palette"
      >
        <input
          ref={inputRef}
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={onKey}
          placeholder="Search screens — λέξεις, voice, journey…"
          aria-label="Search"
        />
        <div className="cmd-list">
          {results.length === 0 && <div className="cmd-row muted">No matches</div>}
          {results.map((r, i) => (
            <button
              type="button"
              key={r.to}
              className={`cmd-row${i === sel ? ' sel' : ''}`}
              onMouseEnter={() => setSel(i)}
              onClick={() => go(r)}
              style={{ width: '100%', border: 'none', background: 'transparent', textAlign: 'left', cursor: 'pointer' }}
            >
              <span className="ic" aria-hidden="true">{r.icon}</span>
              <span>{r.label}</span>
              <span className="gk">{r.greek}</span>
            </button>
          ))}
        </div>
      </motion.div>
    </motion.div>
  )
}
