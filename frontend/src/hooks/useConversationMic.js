import { useState, useRef, useCallback, useEffect } from 'react'

/**
 * Continuous, hands-free microphone with simple energy-based VAD.
 *
 * - Keeps the mic open and reports a live `level` (0..1) for the avatar/waveform.
 * - Detects when you start speaking (`onSpeechStart` — used for barge-in) and
 *   when you stop (after `silenceMs` of quiet) → emits the recorded `onUtterance(blob)`.
 * - `setPaused(true)` halts capture (e.g. while the turn is being processed) and
 *   discards any in-progress recording so half-utterances are never sent.
 *
 * Reuses the MediaRecorder + AnalyserNode pattern from useAudio.js.
 */
export function useConversationMic({
  onUtterance,
  onSpeechStart,
  silenceMs = 1100,
  speechThreshold = 0.08,
  minSpeechMs = 350,
} = {}) {
  const [level, setLevel] = useState(0)
  const [listening, setListening] = useState(false)
  const [permissionDenied, setPermissionDenied] = useState(false)

  const streamRef = useRef(null)
  const ctxRef = useRef(null)
  const analyserRef = useRef(null)
  const rafRef = useRef(null)
  const recRef = useRef(null)
  const chunksRef = useRef([])

  const speakingRef = useRef(false)
  const speechStartRef = useRef(0)
  const lastVoiceRef = useRef(0)
  const pausedRef = useRef(false)
  const discardRef = useRef(false)
  const enabledRef = useRef(false)

  const cb = useRef({ onUtterance, onSpeechStart })
  cb.current = { onUtterance, onSpeechStart }

  const startRecorder = useCallback(() => {
    if (!streamRef.current) return
    chunksRef.current = []
    discardRef.current = false
    let rec
    try {
      rec = new MediaRecorder(streamRef.current, { mimeType: 'audio/webm;codecs=opus' })
    } catch {
      rec = new MediaRecorder(streamRef.current)
    }
    rec.ondataavailable = e => { if (e.data && e.data.size) chunksRef.current.push(e.data) }
    rec.onstop = () => {
      const blob = new Blob(chunksRef.current, { type: 'audio/webm;codecs=opus' })
      chunksRef.current = []
      if (!discardRef.current && blob.size > 1200) cb.current.onUtterance?.(blob)
    }
    rec.start()
    recRef.current = rec
  }, [])

  const finalize = useCallback((discard = false) => {
    discardRef.current = discard
    const rec = recRef.current
    if (rec && rec.state !== 'inactive') { try { rec.stop() } catch { /* noop */ } }
    speakingRef.current = false
  }, [])

  const loop = useCallback(() => {
    const analyser = analyserRef.current
    if (!analyser) return
    const data = new Uint8Array(analyser.frequencyBinCount)
    analyser.getByteTimeDomainData(data)
    let sum = 0
    for (let i = 0; i < data.length; i++) { const v = (data[i] - 128) / 128; sum += v * v }
    const lvl = Math.min(1, Math.sqrt(sum / data.length) * 3.2)
    setLevel(lvl)
    const now = performance.now()

    if (!pausedRef.current) {
      if (lvl > speechThreshold) {
        lastVoiceRef.current = now
        if (!speakingRef.current) {
          speakingRef.current = true
          speechStartRef.current = now
          cb.current.onSpeechStart?.()
          startRecorder()
        }
      } else if (speakingRef.current) {
        if (now - lastVoiceRef.current > silenceMs && now - speechStartRef.current > minSpeechMs) {
          finalize(false)
        }
      }
    }
    rafRef.current = requestAnimationFrame(loop)
  }, [speechThreshold, silenceMs, minSpeechMs, startRecorder, finalize])

  const start = useCallback(async () => {
    if (enabledRef.current) return
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      })
      streamRef.current = stream
      const ctx = new (window.AudioContext || window.webkitAudioContext)()
      const src = ctx.createMediaStreamSource(stream)
      const analyser = ctx.createAnalyser()
      analyser.fftSize = 512
      src.connect(analyser)
      ctxRef.current = ctx
      analyserRef.current = analyser
      enabledRef.current = true
      pausedRef.current = false
      setListening(true)
      rafRef.current = requestAnimationFrame(loop)
    } catch (e) {
      if (e?.name === 'NotAllowedError') setPermissionDenied(true)
      console.error('[useConversationMic] mic error', e)
    }
  }, [loop])

  const stop = useCallback(() => {
    enabledRef.current = false
    setListening(false)
    cancelAnimationFrame(rafRef.current)
    finalize(true)
    streamRef.current?.getTracks().forEach(t => t.stop())
    try { ctxRef.current?.close() } catch { /* noop */ }
    streamRef.current = null; ctxRef.current = null; analyserRef.current = null
    setLevel(0)
  }, [finalize])

  // Pause/resume capture. Pausing discards any half-captured utterance.
  const setPaused = useCallback((p) => {
    pausedRef.current = p
    if (p && speakingRef.current) finalize(true)
  }, [finalize])

  useEffect(() => () => stop(), [stop])

  return { level, listening, permissionDenied, start, stop, setPaused }
}
