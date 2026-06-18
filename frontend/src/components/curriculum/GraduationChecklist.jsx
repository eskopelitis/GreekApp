export default function GraduationChecklist({ graduation }) {
  const missing = graduation?.missing_requirements || []
  const nextSteps = graduation?.next_steps || []
  const eligible = Boolean(graduation?.eligible_to_graduate)

  return (
    <section className={`graduation-checklist card ${eligible ? 'card-success' : ''}`} data-testid="graduation-checklist">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Graduation</div>
          <h2>{eligible ? 'Ready for the next level' : 'A1 graduation checklist'}</h2>
        </div>
        <span className={`status-pill ${eligible ? 'status-pill-good' : 'status-pill-work'}`}>
          {eligible ? 'Eligible' : 'In progress'}
        </span>
      </div>

      <ul className="quiet-list">
        {(missing.length ? missing : nextSteps).slice(0, 5).map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </section>
  )
}
