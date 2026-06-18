import { usePlayback } from '../../hooks/usePlayback'

/**
 * "Hear it" button. Reuses the global playback supervisor via usePlayback, so a
 * new click always supersedes whatever was playing. Pass a STABLE itemId.
 */
export default function PlayButton({
  text,
  itemId,
  ipa = '',
  slow = false,
  label = 'Hear',
  kind = 'reference',
  className = 'btn btn-ghost btn-sm',
  title,
}) {
  const { play, isLoading, isPlaying, errorOf } = usePlayback()
  const id = itemId != null ? itemId : text
  const loading = isLoading(id)
  const playing = isPlaying(id)
  const err = errorOf(id)

  const glyph = loading ? '◌' : playing ? '♫' : '▶'

  return (
    <button
      type="button"
      className={className}
      disabled={!text || loading}
      title={title || (err ? err : 'Hear the Greek')}
      onClick={() => play({ text, itemId: id, slow, kind, purpose: 'reference', ipa })}
    >
      <span aria-hidden="true" className={loading ? 'spin-glyph' : undefined}>{glyph}</span>
      {label && <span>{label}</span>}
    </button>
  )
}
