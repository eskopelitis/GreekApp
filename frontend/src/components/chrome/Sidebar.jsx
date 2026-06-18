import { NavLink } from 'react-router-dom'
import { useApp } from '../../store'
import { NAV_GROUPS } from '../../lib/nav'

export default function Sidebar({ onSearch }) {
  const { state } = useApp()
  const bs = state.backendStatus || {}
  const llm = bs.llm || {}
  const llmOk = bs.llm_available === true || llm.available === true
  const llmLabel = llm.label || llm.provider || 'AI provider'
  const espeak = bs.espeak_ng === true

  return (
    <nav className="rail" aria-label="Primary">
      <div className="brand">
        <div className="brand-mark">Greek<b>Φωνή</b></div>
        <div className="brand-sub">Learn Greek by voice</div>
      </div>

      <button type="button" className="rail-search" onClick={onSearch} aria-label="Open command palette">
        <span aria-hidden="true">⌕</span>
        <span>Jump to…</span>
        <kbd>⌘K</kbd>
      </button>

      <div className="rail-scroll">
        {NAV_GROUPS.map((group) => (
          <div key={group.label}>
            <div className="nav-group-label">{group.label}</div>
            {group.items.map((r) => (
              <NavLink
                key={r.to}
                to={r.to}
                end={r.to === '/'}
                className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
              >
                <span className="ic" aria-hidden="true">{r.icon}</span>
                <span>{r.label}</span>
                <span className="gk">{r.greek}</span>
              </NavLink>
            ))}
          </div>
        ))}
      </div>

      <div className="rail-status">
        <div className="stat-row">
          <span className={`dot ${llmOk ? 'ok' : 'err'}`} />
          <span>{llmLabel}</span>
        </div>
        <div className="stat-row">
          <span className={`dot ${espeak ? 'ok' : 'warn'}`} />
          <span>eSpeak-NG voice</span>
        </div>
      </div>
    </nav>
  )
}
