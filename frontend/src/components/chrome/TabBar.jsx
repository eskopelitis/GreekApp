import { NavLink } from 'react-router-dom'
import { MOBILE_TABS } from '../../lib/nav'

export default function TabBar() {
  return (
    <nav className="tabbar" aria-label="Primary mobile">
      {MOBILE_TABS.map((r) => (
        <NavLink
          key={r.to}
          to={r.to}
          end={r.to === '/'}
          className={({ isActive }) => `tab${isActive ? ' active' : ''}`}
        >
          <span className="ic" aria-hidden="true">{r.icon}</span>
          <span>{r.label}</span>
        </NavLink>
      ))}
    </nav>
  )
}
