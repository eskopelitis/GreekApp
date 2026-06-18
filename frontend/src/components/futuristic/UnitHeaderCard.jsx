/**
 * Section/unit band on the Learn Path, with an optional Guidebook button.
 * tone: 'aegean' | 'lav'
 */
export default function UnitHeaderCard({ eyebrow, title, tone = 'aegean', onGuidebook }) {
  return (
    <div className={`unit-header${tone === 'lav' ? ' lav' : ''}`}>
      <div className="unit-header-meta">
        {eyebrow && <div className="unit-header-eyebrow">{eyebrow}</div>}
        <div className="unit-header-title">{title}</div>
      </div>
      {onGuidebook && (
        <button type="button" className="unit-guidebook" onClick={onGuidebook}>
          <span aria-hidden="true">📖</span> Guidebook
        </button>
      )}
    </div>
  )
}
