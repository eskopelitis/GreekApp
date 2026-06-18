const LABELS = {
  mastered: 'Mastered',
  improving: 'Improving',
  learning: 'Learning',
  weak: 'Weak',
  review_due: 'Review due',
  not_started: 'Not started',
}

export default function ConceptProgressBadge({ status = 'not_started', progress = 0 }) {
  const normalized = status || 'not_started'
  return (
    <span className={`concept-badge concept-badge-${normalized}`} data-testid="concept-progress-badge">
      {LABELS[normalized] || normalized.replaceAll('_', ' ')}
      <span>{Math.round(Number(progress) || 0)}%</span>
    </span>
  )
}
