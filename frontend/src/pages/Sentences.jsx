import { useState, useEffect } from 'react'
import api from '../api'
import { useAudio } from '../hooks/useAudio'
import { usePlayback } from '../hooks/usePlayback'
import { playAudioBlob, prefetchGreekReference } from '../utils/speech'
import PlayButton from '../components/PlayButton'
import ScoreRing from '../components/ScoreRing'
import WaveformDisplay from '../components/WaveformDisplay'

function SentenceDetail({ sentence, onClose }) {
  const { isRecording, audioBlob, audioUrl, duration, waveformData,
          startRecording, stopRecording, playAudio } = useAudio()
  const playback = usePlayback()
  const [analyzing, setAnalyzing] = useState(false)
  const [result, setResult] = useState(null)
  const [feedbackLoading, setFeedbackLoading] = useState(false)
  const [speakingFb, setSpeakingFb] = useState(false)
  const [curriculumReview, setCurriculumReview] = useState(null)

  useEffect(() => {
    if (sentence?.greek) prefetchGreekReference(sentence.greek)
  }, [sentence?.greek])

  const handleToggle = async () => {
    if (isRecording) {
      const blob = await stopRecording()
      if (!blob) return
      setAnalyzing(true)
      try {
        const res = await api.analyzePronunciation(blob, sentence.greek, sentence.ipa, 'sentences')
        setResult(res)
        try {
          const conceptTag = 'a1.reading.short-sentences'
          await api.recordCurriculumAttempt({
            greek: sentence.greek,
            english: sentence.english,
            concept_tag: conceptTag,
            concept_title: 'Short sentence reading',
            level: 'A1',
            section_key: 'reading',
            skill_type: 'pronunciation',
            user_answer: res.heard || '',
            correct_answer: sentence.greek,
            score: res.score,
            pronunciation_score: res.score,
            phoneme_errors: res.errors || [],
            correction: res.heard_match === false ? 'Spoken text did not match the target sentence.' : '',
            ai_feedback: res.feedback || '',
            provider: res.provider,
            model: res.model,
            mastered: res.score >= 85,
          })
          if (res.score < 75) {
            setCurriculumReview(await api.getRemediation({
              concept_tag: conceptTag,
              section_key: 'reading',
              recent_mistake: res.feedback || 'Sentence pronunciation needs a simpler pass.',
            }))
          } else {
            setCurriculumReview(null)
          }
        } catch {}
        // Upgrade the quick feedback with LM coaching in the background.
        if (res.feedback_pending) {
          setFeedbackLoading(true)
          api.getFeedback({
            word: sentence.greek,
            user_phonemes: res.user_phonemes,
            reference_phonemes: res.reference_phonemes,
            language: 'Greek',
          })
            .then(fb => setResult(r => (r ? { ...r, feedback: fb.feedback, feedback_pending: false } : r)))
            .catch(() => {})
            .finally(() => setFeedbackLoading(false))
        }
      } catch {}
      setAnalyzing(false)
    } else {
      setResult(null)
      setCurriculumReview(null)
      await startRecording()
    }
  }

  const speakFeedback = async () => {
    if (!result?.feedback) return
    setSpeakingFb(true)
    try {
      const blob = await api.getTTS(result.feedback)
      if (blob) await playAudioBlob(blob)
    } catch { /* ignore */ }
    finally { setSpeakingFb(false) }
  }

  return (
    <div className="card card-gold" style={{ padding: '2rem', marginTop: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.5rem' }}>
        <div>
          <div className="sentence-greek" style={{ fontSize: '1.6rem' }}>{sentence.greek}</div>
          <div className="sentence-english" style={{ fontSize: '1rem' }}>{sentence.english}</div>
          <div className="sentence-ipa">/{sentence.ipa}/</div>
        </div>
        <button className="btn btn-ghost btn-sm" onClick={onClose}>✕ Close</button>
      </div>

      {sentence.grammar_note && (
        <div className="alert alert-info" style={{ marginBottom: '1.5rem' }}>
          <span>⊞</span>
          <span>{sentence.grammar_note}</span>
        </div>
      )}

      <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start', flexWrap: 'wrap' }}>
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '0.75rem', minWidth: '240px' }}>
          <WaveformDisplay data={waveformData} isRecording={isRecording} height={60} />
          <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'center', alignItems: 'flex-start' }}>
            <PlayButton
              playback={playback}
              text={sentence.greek}
              itemId={`sentence:${sentence.id ?? sentence.greek}`}
              kind="sentence"
              sourcePage="sentences"
              label="♪ Reference"
              loadingLabel="♪ …"
              playingLabel="♪ …"
            />
            <button
              className={`btn ${isRecording ? 'btn-secondary' : 'btn-aegean'} btn-sm`}
              onClick={handleToggle}
              disabled={analyzing}
              style={isRecording ? { borderColor: 'var(--error)', color: 'var(--error)' } : {}}
            >
              {analyzing ? '⋯ Analyzing' : isRecording ? `◼ Stop (${duration}s)` : '● Record'}
            </button>
            {audioUrl && <button className="btn btn-ghost btn-sm" onClick={() => playAudio()}>▶ Replay</button>}
          </div>
        </div>

        {result && (
          <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start', flexWrap: 'wrap' }}>
            <ScoreRing score={result.score} size={100} animate />
            <div className="feedback-box" style={{ maxWidth: '320px', padding: '1rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: '0.75rem', alignItems: 'center', marginBottom: '0.6rem' }}>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.08em' }}>
                  Coach Feedback {feedbackLoading && <span style={{ textTransform: 'none', letterSpacing: 0, color: 'var(--text-muted)' }}>· thinking…</span>}
                </div>
                <button className="btn btn-ghost btn-sm" onClick={speakFeedback} disabled={speakingFb || feedbackLoading}>
                  {speakingFb ? '🔊 …' : '🔊 Hear'}
                </button>
              </div>
              <div className="feedback-text" style={{ fontSize: '0.9rem' }}>{result.feedback}</div>
            </div>
            {curriculumReview?.items?.length > 0 && (
              <div className="feedback-box" style={{ maxWidth: '320px', padding: '1rem' }}>
                <div className="section-title">Recommended review</div>
                <div className="remediation-strip" style={{ marginTop: 0, paddingTop: 0, borderTop: 0 }}>
                  {curriculumReview.items.slice(0, 5).map(item => (
                    <div key={item.id} className="remediation-item">
                      <span>{item.prompt}</span>
                      <strong>{item.greek}</strong>
                      <small>{item.english}</small>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

const THEMES = ['everyday life', 'at a taverna', 'travel & directions', 'family & friends', 'shopping', 'small talk']
const GEN_DIFF = ['beginner', 'easy', 'medium', 'hard']

export default function Sentences() {
  const [sentences, setSentences] = useState([])
  const [phrases, setPhrases] = useState([])
  const [generated, setGenerated] = useState([])
  const [selected, setSelected] = useState(null)
  const [tab, setTab] = useState('sentences')
  const [loading, setLoading] = useState(true)

  // Generator controls
  const [theme, setTheme] = useState(THEMES[0])
  const [difficulty, setDifficulty] = useState('beginner')
  const [count, setCount] = useState(5)
  const [generating, setGenerating] = useState(false)
  const [genError, setGenError] = useState('')

  useEffect(() => {
    Promise.all([api.sentences(), api.phrases(), api.savedSentences().catch(() => [])])
      .then(([s, p, g]) => { setSentences(s); setPhrases(p); setGenerated(g || []) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const generate = async () => {
    setGenerating(true); setGenError(''); setSelected(null)
    try {
      const data = await api.generateSentences({ theme, difficulty, count: Number(count) })
      setGenerated(g => [...(data.sentences || []), ...g])
    } catch (e) {
      setGenError(e.message || 'Could not generate sentences.')
    } finally {
      setGenerating(false)
    }
  }

  const items = tab === 'sentences' ? sentences : tab === 'phrases' ? phrases : generated

  if (loading) return <div style={{ display: 'flex', justifyContent: 'center', padding: '4rem' }}><div className="loading-spinner" /></div>

  return (
    <div>
      <div className="anim-fade">
        <div className="page-title">Sentences & Phrases</div>
        <p className="page-subtitle">Φράσεις — Real Greek with grammar breakdowns and IPA</p>
      </div>

      <div className="tabs anim-fade anim-delay-1">
        <button className={`tab-btn${tab === 'sentences' ? ' active' : ''}`} onClick={() => { setTab('sentences'); setSelected(null) }}>
          Practice ({sentences.length})
        </button>
        <button className={`tab-btn${tab === 'phrases' ? ' active' : ''}`} onClick={() => { setTab('phrases'); setSelected(null) }}>
          Phrases ({phrases.length})
        </button>
        <button className={`tab-btn${tab === 'generated' ? ' active' : ''}`} onClick={() => { setTab('generated'); setSelected(null) }}>
          ✦ Generated ({generated.length})
        </button>
      </div>

      {tab === 'generated' && (
        <div className="card card-glass anim-fade" style={{ marginBottom: '1.2rem' }}>
          <div className="section-title">Generate fresh sentences</div>
          <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', alignItems: 'flex-end' }}>
            <label style={{ display: 'flex', flexDirection: 'column', gap: 4, flex: '1 1 200px' }}>
              <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>Theme</span>
              <input className="input-field" list="sent-themes" value={theme} onChange={e => setTheme(e.target.value)} />
              <datalist id="sent-themes">{THEMES.map(t => <option key={t} value={t} />)}</datalist>
            </label>
            <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
              <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>Difficulty</span>
              <select className="input-field" value={difficulty} onChange={e => setDifficulty(e.target.value)}>
                {GEN_DIFF.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
            </label>
            <label style={{ display: 'flex', flexDirection: 'column', gap: 4, width: 90 }}>
              <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>How many</span>
              <input className="input-field" type="number" min="1" max="10" value={count} onChange={e => setCount(e.target.value)} />
            </label>
            <button className="btn btn-primary" onClick={generate} disabled={generating}>
              {generating ? <span className="loading-spinner" /> : '✦ Generate'}
            </button>
          </div>
          {genError && <div className="alert alert-warn" style={{ marginTop: '0.85rem' }}><span>⚠</span><span>{genError}</span></div>}
        </div>
      )}

      <div className="anim-fade anim-delay-2">
        {items.length === 0 && tab === 'generated' && (
          <div className="card" style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2.5rem' }}>
            No generated sentences yet — pick a theme and tap <strong>Generate</strong>.
          </div>
        )}
        {items.map((item, i) => (
          <div key={i}>
            <div
              className="sentence-card"
              style={{ marginBottom: selected === i ? '0' : '0.5rem', borderRadius: selected === i ? 'var(--radius-lg) var(--radius-lg) 0 0' : 'var(--radius-lg)', borderColor: selected === i ? 'var(--gold-border)' : undefined }}
              onClick={() => setSelected(selected === i ? null : i)}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '1rem' }}>
                <div style={{ flex: 1 }}>
                  <div className="sentence-greek">{item.greek}</div>
                  <div className="sentence-english">{item.english || item.english_meaning}</div>
                  <div className="sentence-ipa">/{item.ipa}/</div>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', alignItems: 'flex-end', flexShrink: 0 }}>
                  {typeof item.difficulty === 'number' && (
                    <div className="difficulty">
                      {Array.from({ length: 3 }, (_, j) => (
                        <span key={j} className={`diff-star ${j < item.difficulty ? 'filled' : 'empty'}`} />
                      ))}
                    </div>
                  )}
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: selected === i ? 'var(--gold)' : 'var(--text-muted)', transition: 'color 0.2s' }}>
                    {selected === i ? '▲ collapse' : '▼ practice'}
                  </span>
                </div>
              </div>
            </div>

            {selected === i && (
              <div style={{ borderRadius: '0 0 var(--radius-lg) var(--radius-lg)', marginBottom: '0.5rem', border: '1px solid var(--gold-border)', borderTop: 'none', background: 'var(--bg-elevated)', padding: '1.5rem' }}>
                <SentenceDetail sentence={item} onClose={() => setSelected(null)} />
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
