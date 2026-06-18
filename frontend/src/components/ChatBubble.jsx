import { motion } from 'framer-motion'

function scoreColor(score) {
  if (score >= 85) return 'var(--success)'
  if (score >= 60) return 'var(--gold)'
  return 'var(--error)'
}

/**
 * One message in the conversation. Bot bubbles show Greek + English + a play
 * button; user bubbles show what was said plus an inline pronunciation score.
 */
export default function ChatBubble({ turn, onPlay, playing }) {
  const isUser = turn.role === 'user'
  return (
    <motion.div
      className={`chat-row ${isUser ? 'user' : 'bot'}`}
      initial={{ opacity: 0, y: 8, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
    >
      <div className="chat-bubble">
        <div className="bubble-el">{turn.text_el || turn.heard}</div>
        {turn.text_en && <div className="bubble-en">{turn.text_en}</div>}

        {isUser && turn.heard && turn.heard !== turn.text_el && (
          <div className="bubble-heard">heard: “{turn.heard}”</div>
        )}

        <div className="bubble-tools">
          {!isUser && onPlay && (
            <button className="bubble-play" onClick={() => onPlay?.(turn.text_el)} disabled={playing}>
              {playing ? '♪ …' : '♪ Play'}
            </button>
          )}
          {isUser && turn.pron_score != null && (
            <span className="bubble-score" style={{ color: scoreColor(turn.pron_score) }}>
              {Math.round(turn.pron_score)}%
            </span>
          )}
        </div>
      </div>
    </motion.div>
  )
}
