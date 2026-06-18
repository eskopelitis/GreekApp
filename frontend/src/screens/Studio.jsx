import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import { useApp } from '../store'
import { useAudio } from '../hooks/useAudio'
import PlayButton from '../components/kit/PlayButton'
import Ring from '../components/kit/Ring'
import Waveform from '../components/kit/Waveform'

const DEFAULT_CATS = ['greetings', 'food', 'numbers', 'family', 'travel']
const DIFFS = ['easy', 'medium', 'hard']
const MODES = [
  { key: 'word', label: 'Word' },
  { key: 'phrase', label: 'Phrase' },
]

function errorSet(errors) {
  const set = new Set()
  for (const e of errors || []) {
    if (typeof e === 'string') set.add(e)
    else if (e && typeof e === 'object') set.add(e.phoneme || e.expected || e.ref || e.symbol || '')
  }
  set.delete('')
  return set
}

export default function Studio() {
  const { state } = useApp()
  const cats = Object.keys(state.vocabulary || {}).length ? Object.keys(state.vocabulary) : DEFAULT_CATS
  const [cat, setCat] = useState(cats[0] || 'greetings')
  const [diff, setDiff] = useState('medium')
  const [mode, setMode] = useState('word')
  const [item, setItem] = useState(null)
  const [seen, setSeen] = useState([])
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [feedback, setFeedback] = useState('')
  const [analyzing, setAnalyzing] = useState(false)
  const [recordingUrl, setRecordingUrl] = useState('')
  const { isRecording, waveformData, startRecording, stopRecording, permissionDenied } = useAudio()

  const next = async (category = cat, practiceMode = mode, difficulty = diff) => {
    setLoading(true)
    setResult(null)
    setFeedback('')
    if (recordingUrl) {
      URL.revokeObjectURL(recordingUrl)
      setRecordingUrl('')
    }
    try {
      const it = await api.pronunciationNext({
        category,
        difficulty,
        mastered_words: seen,
        in_sentence: practiceMode === 'phrase',
      })
      setItem(it)
      setSeen((s) => [...s.slice(-30), it.sentence || it.greek].filter(Boolean))
    } catch {
      setItem({ greek: 'καλημέρα', english: 'Good morning', ipa: 'kaliˈmera' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { next() }, []) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => { if (recordingUrl) URL.revokeObjectURL(recordingUrl) }, [recordingUrl])

  const onCat = (c) => { setCat(c); next(c, mode, diff) }
  const onDiff = (d) => { setDiff(d); next(cat, mode, d) }
  const onMode = (m) => { setMode(m); next(cat, m, diff) }

  const toggleMic = async () => {
    if (!item) return
    if (isRecording) {
      const blob = await stopRecording()
      if (!blob) return
      if (recordingUrl) URL.revokeObjectURL(recordingUrl)
      setRecordingUrl(URL.createObjectURL(blob))
      setAnalyzing(true)
      setResult(null)
      setFeedback('')
      try {
        const target = targetText(item, mode)
        const res = await api.analyzePronunciation(blob, target, mode === 'word' ? item.ipa || '' : '', cat)
        setResult(res)
        if (res.feedback_pending) {
          api.getFeedback({
            word: target,
            user_phonemes: res.user_phonemes,
            reference_phonemes: res.reference_phonemes,
            language: 'Greek',
          }).then((f) => setFeedback(f.feedback || '')).catch(() => {})
        } else if (res.feedback) {
          setFeedback(res.feedback)
        }
      } catch (e) {
        setResult({ error: e?.message || 'Analysis unavailable.' })
      } finally {
        setAnalyzing(false)
      }
    } else {
      startRecording()
    }
  }

  const target = item ? targetText(item, mode) : ''
  const errSet = result ? errorSet(result.errors) : new Set()
  const score = result && !result.error ? Math.round(result.score || 0) : 0
  const coach = coachLine({ result, analyzing, isRecording, mode })
  const phonemes = Array.isArray(result?.reference_phonemes) && result.reference_phonemes.length
    ? result.reference_phonemes
    : splitIpa(item?.ipa)
  const currentCatIndex = Math.max(0, cats.indexOf(cat))

  const playRecording = () => {
    if (!recordingUrl) return
    new Audio(recordingUrl).play().catch(() => {})
  }

  return (
    <div>
      <div className="phead">
        <div>
          <div className="eyebrow">Voice studio · Φωνή</div>
          <h1>Greek <span style={{ color: 'var(--terra)' }}>pronunciation</span></h1>
          <p className="sub">Model, record, compare, and drill the exact Greek sounds that need attention.</p>
        </div>
      </div>

      <div className="row wrap studio-toolbar" style={{ marginBottom: '1.1rem', justifyContent: 'space-between' }}>
        <div className="segmented" role="tablist" aria-label="Category">
          {cats.slice(0, 6).map((c) => (
            <button key={c} className={cat === c ? 'on' : ''} onClick={() => onCat(c)}>{c}</button>
          ))}
        </div>
        <div className="segmented" aria-label="Practice mode">
          {MODES.map((m) => <button key={m.key} className={mode === m.key ? 'on' : ''} onClick={() => onMode(m.key)}>{m.label}</button>)}
        </div>
        <div className="segmented" aria-label="Difficulty">
          {DIFFS.map((d) => <button key={d} className={diff === d ? 'on' : ''} onClick={() => onDiff(d)}>{d}</button>)}
        </div>
      </div>

      <div className="studio coach-phone">
        {loading || !item ? (
          <div className="spinner" />
        ) : (
          <>
            <div className="coach-card">
              <div>
                <div className="coach-name">Coach Eleni</div>
                <div className="coach-copy">{coach}</div>
              </div>
              <div className="coach-avatar" aria-hidden="true">Ε</div>
            </div>

            <div className="coach-stage">
              <Ring value={score || 0} size={92} stroke={8} track="rgba(255,255,255,0.12)">
                <div className="studio-score">{result && !result.error ? `${score}%` : '—'}</div>
              </Ring>

              <TargetDisplay text={target} focus={item.greek} result={result} />
              {mode === 'word' && item.ipa && <div className="ipa coach-ipa">/{item.ipa}/</div>}
              <div className="coach-meaning">{item.english}{item.transliteration ? ` · ${item.transliteration}` : ''}</div>
              {mode === 'phrase' && item.greek && item.sentence && item.sentence !== item.greek && (
                <div className="coach-focus">Focus: <span className="greek">{item.greek}</span></div>
              )}

              <div className="coach-phonemes">
                {phonemes.map((p, idx) => {
                  const bad = errSet.has(p)
                  return <span key={`${p}-${idx}`} className={`coach-phon ${bad ? 'bad' : result ? 'good' : ''}`}>{p}</span>
                })}
              </div>
            </div>

            <div className="coach-wave">
              {isRecording
                ? <Waveform data={waveformData} />
                : analyzing
                  ? <div className="spinner" />
                  : <Waveform level={result && !result.error ? 0.5 : 0.16} />}
            </div>

            {permissionDenied && <div className="feedback-line no coach-feedback">Allow microphone access to record your voice.</div>}
            {result?.error && <div className="feedback-line no coach-feedback">{result.error}</div>}
            {!result?.error && (feedback || result?.feedback) && (
              <div className="coach-feedback">{feedback || result.feedback}</div>
            )}

            <div className="coach-audio-row">
              <PlayButton text={target} itemId={`model-${target}`} label="Coach" className="btn coach-audio" />
              <PlayButton text={target} itemId={`slow-${target}`} slow label="Slow" className="btn coach-audio" />
              <button className="btn coach-audio" onClick={playRecording} disabled={!recordingUrl}>You</button>
            </div>

            <AnimatePresence>
              {result?.heard && !result.error && (
                <motion.div className="coach-heard" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 6 }}>
                  Heard: <span className="greek">{result.heard}</span>
                  {result.heard_match != null && <span className={result.heard_match ? 'ok' : 'no'}>{result.heard_match ? 'match' : 'mismatch'}</span>}
                </motion.div>
              )}
            </AnimatePresence>

            <div className="coach-bottom">
              <button className="coach-round" title="Try again" aria-label="Try again" onClick={() => { setResult(null); setFeedback('') }}>↺</button>
              <button className="coach-round" title="Previous category" aria-label="Previous category" onClick={() => onCat(cats[Math.max(0, currentCatIndex - 1)] || cat)}>‹</button>
              <button className={`coach-mic${isRecording ? ' recording' : ''}`} onClick={toggleMic} disabled={analyzing || !!result?.error} aria-label={isRecording ? 'Stop recording' : 'Start recording'}>
                {analyzing ? '…' : isRecording ? '■' : '🎙'}
              </button>
              <button className="coach-round" title="Next item" aria-label="Next item" onClick={() => next(cat, mode, diff)}>›</button>
              <button className="coach-round" title="Save for review" aria-label="Save for review">◇</button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}

function targetText(item, mode) {
  if (!item) return ''
  return mode === 'phrase' && item.sentence ? item.sentence : item.greek
}

function splitIpa(ipa = '') {
  return String(ipa || '')
    .replace(/[\/[\]]/g, '')
    .split(/\s+|(?=[ˈˌ])/)
    .map((p) => p.trim())
    .filter(Boolean)
}

function coachLine({ result, analyzing, isRecording, mode }) {
  if (isRecording) return mode === 'phrase' ? 'Keep the phrase connected and finish the whole thought.' : 'Hold the stress and say the target clearly.'
  if (analyzing) return 'I’m checking stress, clarity, and the tricky Greek sounds.'
  if (!result || result.error) return 'Listen once, then record. I’ll mark the sounds that need attention.'
  const score = Math.round(result.score || 0)
  if (score >= 88) return 'Strong pass. Try once more and keep the rhythm this steady.'
  if (score >= 76) return 'Close. Compare the model to your recording and smooth the highlighted sound.'
  return 'Pause to troubleshoot. Listen to the model, then record the phrase again.'
}

function TargetDisplay({ text, focus, result }) {
  const score = result && !result.error ? Math.round(result.score || 0) : null
  const tokens = String(text || '').split(/(\s+)/)
  const focusNeedle = normalizeGreek(focus).split(/\s+/)[0] || normalizeGreek(text)
  return (
    <div className="coach-target greek">
      {tokens.map((token, idx) => {
        if (/^\s+$/.test(token)) return token
        const clean = normalizeGreek(token)
        const isFocus = focusNeedle && clean.includes(focusNeedle.slice(0, Math.min(4, focusNeedle.length)))
        let cls = 'pending'
        if (score != null) cls = score >= 86 ? 'good' : (isFocus || tokens.length <= 1 ? (score >= 72 ? 'warn' : 'bad') : 'good')
        return <span key={`${token}-${idx}`} className={cls}>{token}</span>
      })}
    </div>
  )
}

function normalizeGreek(text) {
  return String(text || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^\u0370-\u03ff\s]/g, '')
    .trim()
}
