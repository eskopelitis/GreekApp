import { Link } from 'react-router-dom'
import ConceptProgressBadge from './ConceptProgressBadge'

export default function CurriculumSectionCard({ section, onOpen }) {
  const percent = Math.round(Number(section?.progress) || 0)
  const route = section?.route || '/tutor'

  return (
    <article className="curriculum-section-card card" data-testid="curriculum-section-card">
      <div className="curriculum-card-title-row">
        <h3>{section?.title || 'Section'}</h3>
        <ConceptProgressBadge status={section?.status} progress={percent} />
      </div>
      <div className="progress-bar-wrap">
        <div className="progress-bar-fill aegean" style={{ width: `${Math.min(100, percent)}%` }} />
      </div>
      <div className="curriculum-card-stats">
        <span>{section?.mastered_count || 0} mastered</span>
        <span>{section?.learning_count || 0} learning</span>
        <span>{section?.review_due_count || 0} due</span>
      </div>
      <p>{section?.recommended_next_lesson?.label || 'Practice the next current-level item.'}</p>
      <div className="curriculum-card-actions">
        <button className="btn btn-secondary btn-sm" onClick={() => onOpen?.(section?.key)}>
          Review section
        </button>
        <Link className="btn btn-ghost btn-sm" to={route}>
          Practice
        </Link>
      </div>
    </article>
  )
}
