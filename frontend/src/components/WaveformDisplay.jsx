import { useRef, useEffect } from 'react'

export default function WaveformDisplay({ data = [], isRecording = false, height = 80 }) {
  const canvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    const w = canvas.width
    const h = canvas.height

    ctx.clearRect(0, 0, w, h)

    if (!data.length) {
      // Draw idle flatline
      ctx.beginPath()
      ctx.strokeStyle = 'rgba(0,0,0,0.10)'
      ctx.lineWidth = 1
      ctx.moveTo(0, h / 2)
      ctx.lineTo(w, h / 2)
      ctx.stroke()
      return
    }

    const sliceWidth = w / data.length
    const midY = h / 2

    // Draw waveform
    ctx.beginPath()
    ctx.lineWidth = 2
    ctx.lineJoin = 'round'

    // Gradient stroke
    const grad = ctx.createLinearGradient(0, 0, w, 0)
    grad.addColorStop(0, 'rgba(0,113,227,0.4)')
    grad.addColorStop(0.5, isRecording ? 'rgba(255,59,48,0.85)' : 'rgba(0,113,227,0.85)')
    grad.addColorStop(1, 'rgba(0,113,227,0.4)')
    ctx.strokeStyle = grad

    data.forEach((v, i) => {
      const x = i * sliceWidth
      const y = midY + (v * midY * 0.9)
      if (i === 0) ctx.moveTo(x, y)
      else ctx.lineTo(x, y)
    })
    ctx.stroke()

    // Draw glow
    ctx.beginPath()
    ctx.lineWidth = 6
    const glowGrad = ctx.createLinearGradient(0, 0, w, 0)
    glowGrad.addColorStop(0, 'rgba(0,113,227,0)')
    glowGrad.addColorStop(0.5, isRecording ? 'rgba(255,59,48,0.15)' : 'rgba(0,113,227,0.12)')
    glowGrad.addColorStop(1, 'rgba(0,113,227,0)')
    ctx.strokeStyle = glowGrad

    data.forEach((v, i) => {
      const x = i * sliceWidth
      const y = midY + (v * midY * 0.9)
      if (i === 0) ctx.moveTo(x, y)
      else ctx.lineTo(x, y)
    })
    ctx.stroke()

  }, [data, isRecording])

  return (
    <canvas
      ref={canvasRef}
      className="waveform-canvas"
      width={600}
      height={height}
      style={{ height: `${height}px` }}
    />
  )
}
