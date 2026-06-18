import { useCallback, useRef, useState } from 'react'
import { playReference, stopAllPlayback } from '../utils/speech'

/**
 * Per-item TTS playback state for "play"/"hear" buttons.
 *
 * Every button passes an explicit payload — crucially `text` (the exact Greek to
 * speak) and `itemId` (a STABLE id, never an array index) — so:
 *   • loading/speaking state is tracked for the specific item being played,
 *   • clicking item B while item A is still loading never leaves A "playing"
 *     (a newer call supersedes the older one; stale resolutions are ignored),
 *   • a per-item error state is exposed when synthesis fails.
 *
 * `playReference` itself guarantees the audio layer never plays stale/overlapping
 * clips; this hook mirrors that guarantee into React state.
 */
export function usePlayback() {
  // { id, status: 'loading' | 'playing' } | null
  const [active, setActive] = useState(null)
  const [errors, setErrors] = useState({})   // { [id]: message }
  const seqRef = useRef(0)

  const clearError = useCallback((id) => {
    setErrors(prev => {
      if (!(id in prev)) return prev
      const next = { ...prev }
      delete next[id]
      return next
    })
  }, [])

  const play = useCallback(async (payload = {}) => {
    const id = payload.itemId != null ? payload.itemId : payload.text
    const localSeq = ++seqRef.current
    clearError(id)
    setActive({ id, status: 'loading' })

    try {
      const res = await playReference({
        ...payload,
        onPlaybackStart: () => {
          if (seqRef.current === localSeq) setActive({ id, status: 'playing' })
        },
      })
      if (seqRef.current !== localSeq) return   // a newer click superseded us
      if (res?.superseded) { setActive(a => (a && a.id === id ? null : a)); return }
      setActive(a => (a && a.id === id ? null : a))
    } catch (err) {
      if (seqRef.current !== localSeq) return
      setErrors(prev => ({ ...prev, [id]: err?.message || 'Reference audio is unavailable.' }))
      setActive(a => (a && a.id === id ? null : a))
    }
  }, [clearError])

  const stop = useCallback(() => {
    seqRef.current++
    stopAllPlayback()
    setActive(null)
  }, [])

  const statusOf = useCallback((id) => (active && active.id === id ? active.status : undefined), [active])
  const isLoading = useCallback((id) => statusOf(id) === 'loading', [statusOf])
  const isPlaying = useCallback((id) => statusOf(id) === 'playing', [statusOf])
  const isBusy = useCallback((id) => statusOf(id) != null, [statusOf])
  const errorOf = useCallback((id) => errors[id], [errors])

  return { play, stop, statusOf, isLoading, isPlaying, isBusy, errorOf, active }
}
