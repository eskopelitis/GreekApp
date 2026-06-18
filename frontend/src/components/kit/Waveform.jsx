import { useMemo } from 'react'

/**
 * Voice "ink" waveform. Pass `data` (array of -1..1 samples from useAudio) for a
 * live recording trace, or just `level` (0..1) to animate an idle/playback glow.
 */
export default function Waveform({ data, level = 0, bars = 44, minH = 4, maxH = 86 }) {
  const heights = useMemo(() => {
    if (data && data.length) {
      const step = data.length / bars
      return Array.from({ length: bars }, (_, i) => {
        const amp = Math.abs(data[Math.floor(i * step)] || 0)
        return Math.max(minH, Math.min(maxH, amp * maxH * 1.6 + minH))
      })
    }
    // Idle/playback: a soft symmetric envelope scaled by level.
    const lv = Math.max(0.04, Math.min(1, level))
    return Array.from({ length: bars }, (_, i) => {
      const t = i / (bars - 1)
      const env = Math.sin(t * Math.PI) ** 1.3
      const ripple = 0.55 + 0.45 * Math.sin(t * 9 + 0.6)
      return Math.max(minH, env * ripple * maxH * lv + minH)
    })
  }, [data, level, bars, minH, maxH])

  return (
    <div className="wave" aria-hidden="true">
      {heights.map((h, i) => (
        <i key={i} style={{ height: `${h}px` }} />
      ))}
    </div>
  )
}
