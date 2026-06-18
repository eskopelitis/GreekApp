import { Link } from 'react-router-dom'
import ConceptProgressBadge from './ConceptProgressBadge'

export default function ReviewDueList({ items = [], onRemediate, loadingTag }) {
  return (
    <section className="curriculum-panel card" data-testid="review-due-list">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Spaced review</div>
          <h2>Due today</h2>
        </div>
        <span className="count-pill">{items.length}</span>
      </div>

      {items.length === 0 ? (
        <p className="muted-copy">No CEFR concepts are due. Keep the daily plan light.</p>
      ) : (
        <div className="review-due-list">
          {items.slice(0, 6).map((item) => (
            <div className="review-due-row" key={item.concept_tag}>
              <div>
                <strong>{item.title}</strong>
                <span>{item.section_key}</span>
              </div>
              <div className="concept-row-actions">
                <ConceptProgressBadge status={item.status} progress={item.progress} />
                <button
                  className="btn btn-secondary btn-sm"
                  onClick={() => onRemediate?.(item)}
                  disabled={loadingTag === item.concept_tag}
                >
                  Repair
                </button>
                <Link className="btn btn-ghost btn-sm" to={item.route || '/tutor'}>
                  Open
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  )
}
