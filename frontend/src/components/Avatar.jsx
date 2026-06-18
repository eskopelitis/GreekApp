import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'

/**
 * A friendly, animated face. It blinks on a timer, smiles when idle/listening,
 * and "talks" (mouth opens and closes) while `state === 'speaking'`.
 *
 * Props:
 *   state: 'idle' | 'listening' | 'speaking' | 'thinking'
 *   size:  pixel size of the face (default 132)
 *   level: optional 0..1 live amplitude — when provided, the mouth opens in real
 *          time with the actual voice (lip-sync), overriding the fake loop.
 */
export default function Avatar({ state = 'idle', size = 132, level = null }) {
  const [blink, setBlink] = useState(false)
  const live = level != null

  // Natural, slightly irregular blinking.
  useEffect(() => {
    let timeout
    const loop = () => {
      const next = 2200 + Math.random() * 3200
      timeout = setTimeout(() => {
        setBlink(true)
        setTimeout(() => setBlink(false), 130)
        loop()
      }, next)
    }
    loop()
    return () => clearTimeout(timeout)
  }, [])

  const speaking = state === 'speaking'
  const listening = state === 'listening'
  const eyeScaleY = blink ? 0.1 : 1

  return (
    <div className={`avatar ${state}`} style={{ width: size, height: size }}>
      <div className="avatar-halo" />
      <motion.svg
        className="avatar-face"
        width={size}
        height={size}
        viewBox="0 0 120 120"
        animate={{ y: speaking ? [0, -1.5, 0] : 0 }}
        transition={{ duration: 0.5, repeat: speaking ? Infinity : 0 }}
      >
        <defs>
          <radialGradient id="faceGrad" cx="50%" cy="38%" r="70%">
            <stop offset="0%" stopColor="#FFFFFF" />
            <stop offset="55%" stopColor="#EAF1FF" />
            <stop offset="100%" stopColor="#D7E4FB" />
          </radialGradient>
          <linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#0071E3" />
            <stop offset="100%" stopColor="#5E5CE6" />
          </linearGradient>
        </defs>

        {/* Face */}
        <circle cx="60" cy="60" r="52" fill="url(#faceGrad)" stroke="url(#ringGrad)" strokeWidth="2.5" />

        {/* Cheeks */}
        <ellipse cx="38" cy="72" rx="7" ry="4.5" fill="#FFB7C5" opacity="0.5" />
        <ellipse cx="82" cy="72" rx="7" ry="4.5" fill="#FFB7C5" opacity="0.5" />

        {/* Eyes (blink by squashing vertically) */}
        <motion.g animate={{ scaleY: eyeScaleY }} style={{ transformOrigin: '44px 54px' }} transition={{ duration: 0.08 }}>
          <ellipse cx="44" cy="54" rx="5.2" ry="7" fill="#1D1D1F" />
          <circle cx="46" cy="51.5" r="1.7" fill="#fff" />
        </motion.g>
        <motion.g animate={{ scaleY: eyeScaleY }} style={{ transformOrigin: '76px 54px' }} transition={{ duration: 0.08 }}>
          <ellipse cx="76" cy="54" rx="5.2" ry="7" fill="#1D1D1F" />
          <circle cx="78" cy="51.5" r="1.7" fill="#fff" />
        </motion.g>

        {/* Mouth */}
        {live ? (
          // Real-time lip-sync: mouth height tracks the actual voice amplitude.
          <ellipse cx="60" cy="82" rx={11} ry={Math.max(1.5, 1.5 + level * 9)} fill="#C2417A" />
        ) : speaking ? (
          <motion.ellipse
            cx="60" cy="82" rx="11" fill="#C2417A"
            animate={{ ry: [3, 9, 4, 8, 3] }}
            transition={{ duration: 0.6, repeat: Infinity, ease: 'easeInOut' }}
          />
        ) : (
          <motion.path
            d={listening ? 'M48 80 Q60 90 72 80' : 'M48 80 Q60 88 72 80'}
            stroke="#C2417A"
            strokeWidth="3.5"
            strokeLinecap="round"
            fill="none"
            animate={{ d: listening ? ['M48 80 Q60 88 72 80', 'M48 80 Q60 92 72 80'] : 'M48 80 Q60 88 72 80' }}
            transition={{ duration: 1.4, repeat: listening ? Infinity : 0, ease: 'easeInOut' }}
          />
        )}
      </motion.svg>
    </div>
  )
}
