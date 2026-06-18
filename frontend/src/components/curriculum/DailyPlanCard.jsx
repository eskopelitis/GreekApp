export default function DailyPlanCard({ plan, onRefresh, refreshing }) {
  return (
    <section className="curriculum-panel card" data-testid="daily-plan-card">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">{plan?.cached ? 'Cached for today' : 'Today'}</div>
          <h2>{plan?.title || "Today's Greek Plan"}</h2>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={onRefresh} disabled={refreshing}>
          {refreshing ? 'Refreshing...' : 'Refresh'}
        </button>
      </div>

      <ol className="daily-plan-steps">
        {(plan?.steps || []).slice(0, 4).map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>

      <div className="provider-line">
        <span>source: {plan?.source || 'fallback'}</span>
      </div>
    </section>
  )
}
