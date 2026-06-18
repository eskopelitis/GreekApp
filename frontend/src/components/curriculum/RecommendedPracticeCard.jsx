import { Link } from 'react-router-dom'

export default function RecommendedPracticeCard({ recommendation, onStart, starting, started }) {
  const rec = recommendation || {}

  return (
    <section className="recommended-practice card card-aegean" data-testid="recommended-practice-card">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Recommended practice</div>
          <h2>{rec.title || 'Start current-level practice'}</h2>
        </div>
        <span className="status-pill status-pill-work">{rec.section_key || 'A1'}</span>
      </div>

      <p>{rec.reason || 'Chosen from weak, review-due, or not-yet-started concepts.'}</p>

      <div className="provider-line">
        <span>provider: {rec.provider || 'fallback'}</span>
        {rec.model && <span>model: {rec.model}</span>}
        <span>source: {rec.source || 'progress_engine'}</span>
      </div>

      {started && (
        <div className="inline-success" data-testid="recommended-started">
          Lesson queued in Tutor.
        </div>
      )}

      <div className="curriculum-card-actions">
        <button className="btn btn-primary" onClick={() => onStart?.(rec)} disabled={starting}>
          {starting ? 'Creating...' : 'Start lesson'}
        </button>
        <Link className="btn btn-ghost" to={rec.route || '/tutor'}>
          Open practice
        </Link>
      </div>
    </section>
  )
}
