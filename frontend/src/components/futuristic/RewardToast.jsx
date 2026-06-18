import { AnimatePresence, motion } from 'framer-motion'
import { useEffect } from 'react'

/**
 * Elegant completion toast (lesson passed, checkpoint cleared, level up).
 * Controlled: pass `reward={{ icon, title, sub }}` to show; null to hide.
 * Auto-dismisses after `duration` ms and calls onDone.
 */
export default function RewardToast({ reward, duration = 2600, onDone }) {
  useEffect(() => {
    if (!reward) return undefined
    const t = setTimeout(() => onDone?.(), duration)
    return () => clearTimeout(t)
  }, [reward, duration, onDone])

  return (
    <AnimatePresence>
      {reward && (
        <motion.div
          className="reward-toast"
          role="status"
          aria-live="polite"
          initial={{ opacity: 0, y: 30, scale: 0.9 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 20, scale: 0.95 }}
          transition={{ type: 'spring', stiffness: 360, damping: 26 }}
        >
          <span className="reward-toast-ic" aria-hidden="true">{reward.icon || '✓'}</span>
          <div>
            <div className="reward-toast-title">{reward.title}</div>
            {reward.sub && <div className="reward-toast-sub">{reward.sub}</div>}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
