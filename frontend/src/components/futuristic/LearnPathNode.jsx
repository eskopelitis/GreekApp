import { motion } from 'framer-motion'

const KIND_ICON = {
  lesson: '✎',
  pronunciation: '◉',
  vocabulary: '◈',
  sentence_builder: '⊞',
  conversation_challenge: '✺',
  review: '↺',
  checkpoint: '⚑',
  repair: '✛',
  boss_challenge: '★',
}

const STATE_BADGE = { completed: '✓', current: '▸', locked: '🔒' }

/**
 * A single node on the vertical Learn Path.
 * kind: node_type · state: 'completed' | 'current' | 'unlocked' | 'locked'
 */
export default function LearnPathNode({
  kind = 'lesson',
  state = 'locked',
  caption,
  onClick,
  index = 0,
}) {
  const locked = state === 'locked'
  const stateClass = state === 'unlocked' ? '' : ` ${state}`
  return (
    <div className={`learn-node-slot ${state}`}>
      <motion.button
        type="button"
        className={`learn-node kind-${kind}${stateClass}`}
        onClick={locked ? undefined : onClick}
        disabled={locked}
        aria-label={`${caption || kind} — ${state}`}
        transition={{ duration: 0.12, delay: Math.min(index * 0.015, 0.12), ease: [0.22, 1, 0.36, 1] }}
        whileHover={locked ? undefined : { y: -2, scale: 1.04 }}
        whileTap={locked ? undefined : { scale: 0.96 }}
      >
        <span aria-hidden="true">{KIND_ICON[kind] || '●'}</span>
        {STATE_BADGE[state] && (
          <span className="learn-node-badge" aria-hidden="true">{STATE_BADGE[state]}</span>
        )}
      </motion.button>
      {caption && <span className="learn-node-caption">{caption}</span>}
    </div>
  )
}
