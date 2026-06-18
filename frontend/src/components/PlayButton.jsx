/**
 * The one button every "play / hear Greek" control should use.
 *
 * It is deliberately dumb: the PARENT owns a single `usePlayback()` instance and
 * passes it in, so all sibling buttons share per-item state (only one shows
 * "playing", clicking another supersedes the first). The button always sends an
 * explicit `text` (the exact Greek to speak) bound to a STABLE `itemId` — never
 * an array index — which is what stops audio for one item ever playing for
 * another.
 *
 * Props:
 *   playback   a usePlayback() instance from the parent (required)
 *   text       the exact Greek target text to speak (required)
 *   itemId     stable id for this item (defaults to `text`)
 *   kind       word | sentence | alphabet | grammar_example | bot_reply | ...
 *   slow       request the slow reference voice
 *   sourcePage diagnostic tag
 *   label / loadingLabel / playingLabel   button face per state
 */
export default function PlayButton({
  playback,
  text,
  itemId,
  kind = 'reference',
  purpose = 'reference',
  slow = false,
  sourcePage,
  label = '▶ Play',
  loadingLabel = '…',
  playingLabel = '♪ …',
  className = 'btn btn-ghost btn-sm',
  title,
  style,
  disabled = false,
  stopPropagation = true,
  showError = true,
}) {
  const id = itemId != null ? itemId : text
  const status = playback.statusOf(id)
  const busy = status != null
  const err = playback.errorOf(id)

  const onClick = (e) => {
    if (stopPropagation) e.stopPropagation()
    if (!text) return
    playback.play({ text, itemId: id, kind, purpose, slow, sourcePage })
  }

  return (
    <>
      <button
        type="button"
        className={className}
        style={style}
        title={title}
        disabled={disabled || !text}
        aria-busy={busy || undefined}
        data-testid={`play-${id}`}
        onClick={onClick}
      >
        {status === 'loading' ? loadingLabel : status === 'playing' ? playingLabel : label}
      </button>
      {showError && err && (
        <span
          role="alert"
          className="tts-error"
          style={{ display: 'block', fontFamily: 'var(--font-mono)', fontSize: '0.65rem', color: 'var(--warning)', marginTop: '0.3rem' }}
        >
          {err}
        </span>
      )}
    </>
  )
}
