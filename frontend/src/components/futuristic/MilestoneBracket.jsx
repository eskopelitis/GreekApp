/**
 * Horizontal CEFR milestone bracket: A1 → A2 → B1 → B2 → C1 → C2.
 * stages: [{ id, name, state }] where state ∈ 'done' | 'current' | 'todo'.
 * Connector before a 'done'/'current' stage is filled.
 */
export default function MilestoneBracket({ stages }) {
  return (
    <div className="milestones" role="list" aria-label="CEFR milestone progress">
      {stages.map((s, i) => {
        const prevReached = i > 0 && stages[i - 1].state !== 'todo'
        const reached = s.state !== 'todo'
        return (
          <div key={s.id} style={{ display: 'contents' }}>
            {i > 0 && (
              <span className={`milestone-link${prevReached && reached ? ' filled' : ''}`} aria-hidden="true" />
            )}
            <div className={`milestone ${s.state}`} role="listitem" aria-current={s.state === 'current' ? 'step' : undefined}>
              <span className="milestone-dot">{s.state === 'done' ? '✓' : s.id}</span>
              <span className="milestone-name">{s.name || s.id}</span>
            </div>
          </div>
        )
      })}
    </div>
  )
}
