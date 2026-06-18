import FuturisticCard from './FuturisticCard'

/**
 * The humane habit layer (Phase 2): visible streak, earned freezes, a modest
 * mastery-based daily goal, a specific deterministic nudge, and the low-floor
 * "quick win" CTA. No XP, no leagues, no hearts — never punishing.
 */
const GOAL_OPTIONS = [
  { value: 'clear_due', label: 'Clear due reviews' },
  { value: 'quick', label: 'One quick session' },
  { value: 'one_roleplay', label: 'One short roleplay' },
  { value: 'full_lesson', label: 'One full lesson' },
]

export default function RetentionRail({ retention, quickPick, onQuickStart, onSetGoal, quickBusy }) {
  if (!retention) return null
  const streak = retention.streak || 0
  const freezes = retention.freezes_available || 0
  const pool = retention.pool || {}
  const accumulated = pool.accumulated || 0
  const required = pool.required_examples || 50
  const poolPct = Math.min(100, Math.round((accumulated / required) * 100))
  const goal = retention.daily_goal || 'clear_due'
  const goalMet = retention.goal_met_today

  return (
    <FuturisticCard pad="sm" delay={0.03}>
      <div className="retention-rail" data-testid="retention-rail">
        <div className="retention-streak">
          <div className="retention-streak-num">{streak}</div>
          <div>
            <div className="retention-streak-label">day streak</div>
            <div className="retention-streak-sub">
              {retention.at_risk ? 'Active yesterday — keep it alive today' : retention.active_today ? 'Counted today ✓' : 'Best: ' + (retention.longest_streak || streak)}
            </div>
          </div>
        </div>

        <div className="retention-meta">
          <div className="retention-chip" title="Earned freezes auto-cover a missed day">
            <span aria-hidden="true">❄</span> {freezes} freeze{freezes === 1 ? '' : 's'}
          </div>
          <div className="retention-goal">
            <label className="retention-goal-label">
              Daily goal
              <select
                className="retention-goal-select"
                value={goal}
                onChange={(e) => onSetGoal?.(e.target.value)}
              >
                {GOAL_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            </label>
            <span className={`retention-goal-state ${goalMet ? 'met' : ''}`}>{goalMet ? 'Done today' : 'Open'}</span>
          </div>
        </div>

        <div className="retention-pool" title={`${accumulated} of ${required} mastery examples toward your level`}>
          <div className="retention-pool-bar"><div className="retention-pool-fill" style={{ width: `${poolPct}%` }} /></div>
          <div className="retention-pool-label">{accumulated}/{required} mastery examples</div>
        </div>

        {retention.nudge && <p className="retention-nudge">{retention.nudge}</p>}

        <button
          className="btn btn-secondary retention-quick"
          onClick={() => onQuickStart?.(quickPick)}
          disabled={quickBusy}
          data-testid="quick-win-cta"
        >
          {quickBusy ? 'Opening…' : `${quickPick?.title || '2-minute warm-up'} · 2 min`}
        </button>
      </div>
    </FuturisticCard>
  )
}
