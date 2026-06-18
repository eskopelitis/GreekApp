import ConceptProgressBadge from './ConceptProgressBadge'

export default function WeakConceptsPanel({ concepts = [], remediation, onRemediate, loadingTag }) {
  return (
    <section className="curriculum-panel card" data-testid="weak-concepts-panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Needs repair</div>
          <h2>Weak concepts</h2>
        </div>
        <span className="count-pill">{concepts.length}</span>
      </div>

      {concepts.length === 0 ? (
        <p className="muted-copy">No weak concepts yet. New attempts will calibrate this list.</p>
      ) : (
        <div className="concept-list">
          {concepts.slice(0, 5).map((concept) => (
            <div className="concept-list-row" key={concept.concept_tag}>
              <div>
                <strong>{concept.title}</strong>
                <span>{concept.recent_mistake || concept.description}</span>
              </div>
              <div className="concept-row-actions">
                <ConceptProgressBadge status={concept.status} progress={concept.progress} />
                <button
                  className="btn btn-secondary btn-sm"
                  onClick={() => onRemediate?.(concept)}
                  disabled={loadingTag === concept.concept_tag}
                >
                  {loadingTag === concept.concept_tag ? 'Loading...' : 'Review'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {remediation?.items?.length > 0 && (
        <div className="remediation-strip" data-testid="remediation-items">
          <div className="eyebrow">Recommended follow-up</div>
          {remediation.items.slice(0, 5).map((item) => (
            <div key={item.id} className="remediation-item">
              <span>{item.prompt}</span>
              <strong>{item.greek}</strong>
              <small>{item.english}</small>
            </div>
          ))}
        </div>
      )}
    </section>
  )
}
