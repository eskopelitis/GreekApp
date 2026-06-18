import { useState, useRef, useCallback, useEffect } from 'react'

export function useAudio() {
  const [isRecording, setIsRecording] = useState(false)
  const [audioBlob, setAudioBlob] = useState(null)
  const [audioUrl, setAudioUrl] = useState(null)
  const [duration, setDuration] = useState(0)
  const [waveformData, setWaveformData] = useState([])
  const [permissionDenied, setPermissionDenied] = useState(false)

  const mediaRecorderRef = useRef(null)
  const chunksRef = useRef([])
  const streamRef = useRef(null)
  const analyserRef = useRef(null)
  const animFrameRef = useRef(null)
  const timerRef = useRef(null)
  const startTimeRef = useRef(null)

  const startWaveformCapture = useCallback((stream) => {
    const ctx = new AudioContext()
    const source = ctx.createMediaStreamSource(stream)
    const analyser = ctx.createAnalyser()
    analyser.fftSize = 128
    source.connect(analyser)
    analyserRef.current = analyser

    const tick = () => {
      const data = new Uint8Array(analyser.frequencyBinCount)
      analyser.getByteTimeDomainData(data)
      const normalized = Array.from(data).map(v => (v - 128) / 128)
      setWaveformData(normalized)
      animFrameRef.current = requestAnimationFrame(tick)
    }
    tick()
  }, [])

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream
      startWaveformCapture(stream)

      chunksRef.current = []
      const mr = new MediaRecorder(stream, { mimeType: 'audio/webm;codecs=opus' })
      mediaRecorderRef.current = mr

      mr.ondataavailable = e => {
        if (e.data.size > 0) chunksRef.current.push(e.data)
      }

      mr.start(100)
      setIsRecording(true)
      setAudioBlob(null)
      setAudioUrl(null)
      startTimeRef.current = Date.now()

      timerRef.current = setInterval(() => {
        setDuration(Math.floor((Date.now() - startTimeRef.current) / 1000))
      }, 500)

    } catch (err) {
      if (err.name === 'NotAllowedError') setPermissionDenied(true)
      console.error('Mic error:', err)
    }
  }, [startWaveformCapture])

  const stopRecording = useCallback(() => {
    return new Promise(resolve => {
      if (!mediaRecorderRef.current) return resolve(null)

      mediaRecorderRef.current.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm;codecs=opus' })
        const url = URL.createObjectURL(blob)
        setAudioBlob(blob)
        setAudioUrl(url)
        resolve(blob)
      }

      mediaRecorderRef.current.stop()
      streamRef.current?.getTracks().forEach(t => t.stop())
      cancelAnimationFrame(animFrameRef.current)
      clearInterval(timerRef.current)
      setIsRecording(false)
      setWaveformData([])
    })
  }, [])

  const playAudio = useCallback((url) => {
    const src = url || audioUrl
    if (!src) return
    const audio = new Audio(src)
    audio.play()
  }, [audioUrl])

  useEffect(() => {
    return () => {
      cancelAnimationFrame(animFrameRef.current)
      clearInterval(timerRef.current)
      streamRef.current?.getTracks().forEach(t => t.stop())
    }
  }, [])

  return {
    isRecording, audioBlob, audioUrl, duration, waveformData, permissionDenied,
    startRecording, stopRecording, playAudio,
  }
}
