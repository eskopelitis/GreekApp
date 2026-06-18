import { motion } from 'framer-motion'

/**
 * The single hero CTA of the dashboard — "Study Next".
 * title: what to do next · reason: why · cta: button label.
 */
const SHAPE_LABELS = {
  new_concept: 'New concept',
  consolidation: 'Consolidation',
  story: 'Story · input',
  conversation_heavy: 'Conversation',
}

export default function StudyNextCard({
  title = 'Continue your path',
  reason,
  shape,
  shapeReason,
  eyebrow = 'Study Next',
  cta = 'Start',
  onClick,
  disabled = false,
}) {
  return (
    <motion.button
      type="button"
      className="study-next"
      onClick={onClick}
      disabled={disabled}
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
      whileHover={{ y: -3, boxShadow: '0 26px 60px rgba(124,58,237,0.38)' }}
      whileTap={{ scale: 0.985 }}
      aria-label={`Study next: ${title}${reason ? `. ${reason}` : ''}`}
    >
      <span className="study-next-eyebrow">
        {eyebrow}{shape && SHAPE_LABELS[shape] ? ` · ${SHAPE_LABELS[shape]}` : ''}
      </span>
      <span className="study-next-title">{title}</span>
      {(shapeReason || reason) && <span className="study-next-reason">{shapeReason || reason}</span>}
      <span className="study-next-cta" aria-hidden="true">
        {cta} <span style={{ fontSize: '1.05em' }}>→</span>
      </span>
    </motion.button>
  )
}
