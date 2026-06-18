import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { useApp } from '../store'

export const DESKTOP_ROUTES = [
  { to: '/',             icon: '⌂', label: 'Home',          greek: 'Αρχή'      },
  { to: '/learn',        icon: '◇', label: 'Learn Path',    greek: 'Μονοπάτι'  },
  { to: '/conversation', icon: '✺', label: 'Conversation',  greek: 'Συνομιλία' },
  { to: '/lab',          icon: '◉', label: 'Pronunciation', greek: 'Φωνή'      },
  { to: '/sentences',    icon: '❝', label: 'Sentences',     greek: 'Φράσεις'   },
  { to: '/songs',        icon: '♪', label: 'Songs',         greek: 'Τραγούδια' },
  { to: '/video',        icon: '▶', label: 'Video',         greek: 'Βίντεο'    },
  { to: '/vocabulary',   icon: '◈', label: 'Vocabulary',    greek: 'Λέξεις'    },
  { to: '/grammar',      icon: '⊞', label: 'Grammar',       greek: 'Γραμμ.'    },
  { to: '/alphabet',     icon: 'Α', label: 'Alphabet',      greek: 'Αλφάβητο'  },
  { to: '/tutor',        icon: '✦', label: 'AI Tutor',      greek: 'Μάθημα'    },
  { to: '/analytics',    icon: '◎', label: 'Progress',      greek: 'Πρόοδος'   },
]

export const PRIMARY_MOBILE_ROUTES = [
  { to: '/',          icon: '⌂', label: 'Today' },
  { to: '/learn',     icon: '◇', label: 'Learn' },
  { to: '/lab',       icon: '◉', label: 'Practice' },
  { to: '/video',     icon: '▶', label: 'Video' },
  { to: '/analytics', icon: '◎', label: 'Progress' },
]

export const MORE_ROUTES = [
  { to: '/vocabulary',   icon: '◈', label: 'Vocabulary' },
  { to: '/grammar',      icon: '⊞', label: 'Grammar' },
  { to: '/alphabet',     icon: 'Α', label: 'Alphabet' },
  { to: '/sentences',    icon: '❝', label: 'Sentences' },
  { to: '/songs',        icon: '♪', label: 'Songs' },
  { to: '/tutor',        icon: '✦', label: 'AI Tutor' },
  { to: '/conversation', icon: '✺', label: 'Conversation' },
]

function RouteLink({ route, compact = false, onClick }) {
  return (
    <NavLink
      to={route.to}
      end={route.to === '/'}
      className={({ isActive }) => `${compact ? 'bottom-nav-link' : 'nav-link'}${isActive ? ' active' : ''}`}
      onClick={onClick}
    >
      <span className={compact ? 'bottom-nav-icon' : 'nav-icon'} aria-hidden="true">{route.icon}</span>
      <span className={compact ? 'bottom-nav-label' : undefined}>{route.label}</span>
      {!compact && route.greek && <span className="nav-greek">{route.greek}</span>}
    </NavLink>
  )
}

export default function Navigation() {
  const { state } = useApp()
  const { backendStatus } = state
  const [moreOpen, setMoreOpen] = useState(false)

  const llm = backendStatus?.llm
  const lmOk = backendStatus?.llm_available === true || llm?.available === true
  const llmLabel = llm?.label || 'AI Provider'
  const espeak = backendStatus?.espeak_ng === true

  return (
    <>
      <nav className="nav-sidebar" aria-label="Primary navigation">
        <div className="nav-logo">
          <div className="nav-logo-greek">GreekΦωνή</div>
          <div className="nav-logo-sub">Daily pronunciation coach</div>
        </div>

        <div className="nav-section-label">Navigate</div>

        <div className="nav-links">
          {DESKTOP_ROUTES.map(route => <RouteLink key={route.to} route={route} />)}
        </div>

        <div className="nav-status">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', marginBottom: '0.3rem' }}>
            <span className={`status-dot ${lmOk ? 'ok' : 'err'}`} />
            <span className="status-label">{llmLabel}</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
            <span className={`status-dot ${espeak ? 'ok' : 'warn'}`} />
            <span className="status-label">eSpeak-NG</span>
          </div>
        </div>
      </nav>

      <nav className="bottom-nav" aria-label="Mobile primary navigation">
        {PRIMARY_MOBILE_ROUTES.map(route => (
          <RouteLink key={route.to} route={route} compact onClick={() => setMoreOpen(false)} />
        ))}
        <button
          type="button"
          className={`bottom-more-btn${moreOpen ? ' active' : ''}`}
          aria-expanded={moreOpen}
          aria-label={moreOpen ? 'Close more sections' : 'Open more sections'}
          aria-controls="mobile-more-sheet"
          onClick={() => setMoreOpen(open => !open)}
        >
          <span className="bottom-nav-icon">☰</span>
          <span className="bottom-nav-label">More</span>
        </button>
      </nav>

      {moreOpen && <button className="more-backdrop" aria-label="Close more menu" onClick={() => setMoreOpen(false)} />}
      <aside
        id="mobile-more-sheet"
        className={`more-sheet${moreOpen ? ' open' : ''}`}
        aria-hidden={!moreOpen}
        aria-label="Secondary navigation"
      >
        <div className="more-sheet-handle" />
        <div className="more-sheet-title">More practice</div>
        <div className="more-sheet-grid">
          {MORE_ROUTES.map(route => (
            <RouteLink key={route.to} route={route} compact onClick={() => setMoreOpen(false)} />
          ))}
        </div>
      </aside>
    </>
  )
}
