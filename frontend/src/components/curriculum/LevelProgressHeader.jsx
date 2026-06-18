import ConceptProgressBadge from './ConceptProgressBadge'

export default function LevelProgressHeader({ progress, onStartLevelCheck, busy }) {
  const graduation = progress?.graduation || {}
  const percent = Math.round(Number(progress?.overall_progress) || 0)

  return (
    <section className="curriculum-header card-glass" data-testid="level-progress-header">
      <div className="curriculum-header-copy">
        <div className="eyebrow">Current CEFR level</div>
        <h1>{progress?.level || 'A1'} Curriculum Dashboard</h1>
        <p>
          Focused practice across grammar, vocabulary, pronunciation, and core A1 skills.
        </p>
      </div>

      <div className="curriculum-readiness">
        <div className="curriculum-readiness-top">
          <span>{progress?.level || 'A1'} readiness</span>
          <strong>{percent}%</strong>
        </div>
        <div className="progress-bar-wrap">
          <div className="progress-bar-fill" style={{ width: `${Math.min(100, percent)}%` }} />
        </div>
        <div className="curriculum-header-meta">
          <ConceptProgressBadge
            status={graduation.eligible_to_graduate ? 'mastered' : 'learning'}
            progress={graduation.overall_readiness ?? percent}
          />
          <span>Next: {progress?.next_level || 'A2'}</span>
        </div>
        <button className="btn btn-primary" onClick={onStartLevelCheck} disabled={busy}>
          {busy ? 'Starting...' : 'Start level check'}
        </button>
      </div>
    </section>
  )
}
