import { useState, useEffect, useCallback } from 'react'
import { useApp } from '../store'
import { useAudio } from '../hooks/useAudio'
import api from '../api'
import { playAudioBlob, playReference as playReferenceAudio, prefetchGreekReference } from '../utils/speech'
import SentenceScore from '../components/SentenceScore'
import PhonemeVisualizer from '../components/PhonemeVisualizer'
import WaveformDisplay from '../components/WaveformDisplay'

const CATEGORIES = ['greetings', 'numbers', 'food', 'family', 'colors', 'verbs', 'travel', 'body', 'adjectives']

export default function PronunciationLab() {
  const { state } = useApp()
  const { vocabulary } = state

  const [selectedCat, setSelectedCat] = useState('greetings')
  const [wordIndex, setWordIndex]     = useState(0)
  const [customWord, setCustomWord]   = useState('')
  const [useCustom, setUseCustom]     = useState(false)
  const [analyzing, setAnalyzing]     = useState(false)
  const [result, setResult]           = useState(null)
  const [error, setError]             = useState(null)
  const [referenceNotice, setReferenceNotice] = useState(null)
  const [referencePlaying, setReferencePlaying] = useState(false)
  const [attempts, setAttempts]       = useState(0)
  const [genItem, setGenItem]         = useState(null)   // LM-generated adaptive item
  const [mastered, setMastered]       = useState([])     // words passed this session
  const [genLoading, setGenLoading]   = useState(false)
  const [feedbackLoading, setFeedbackLoading] = useState(false)
  const [speakingFb, setSpeakingFb]   = useState(false)
  const [curriculumReview, setCurriculumReview] = useState(null)
  const [qualityNotice, setQualityNotice] = useState(null)
  const [shadowResult, setShadowResult] = useState(null)
  const [shadowing, setShadowing]     = useState(false)

  const { isRecording, audioBlob, audioUrl, duration, waveformData,
          permissionDenied, startRecording, stopRecording, playAudio } = useAudio()

  const words = vocabulary[selectedCat] || []
  const currentWord = useCustom ? null : words[wordIndex]
  const displayGreek = genItem ? (genItem.sentence || genItem.greek)
    : useCustom ? customWord : currentWord?.greek || ''
  const displayIpa   = genItem ? genItem.ipa
    : useCustom ? '' : currentWord?.ipa || ''
  const displayTrans = genItem ? genItem.transliteration
    : useCustom ? '' : currentWord?.transliteration || ''
  const displayEng   = genItem ? genItem.english
    : useCustom ? '' : currentWord?.english || ''

  const fetchNext = async (inSentence = false) => {
    setGenLoading(true); setError(null); setResult(null); setReferenceNotice(null); setCurriculumReview(null); setQualityNotice(null); setShadowResult(null)
    try {
      const difficulty = mastered.length >= 6 ? 'hard' : mastered.length >= 3 ? 'medium' : 'easy'
      const item = await api.pronunciationNext({
        category: selectedCat, difficulty, mastered_words: mastered, in_sentence: inSentence,
      })
      setGenItem(item); setUseCustom(false); setAttempts(0)
    } catch (e) {
      setError(e.message || 'Could not generate a new item.')
    } finally {
      setGenLoading(false)
    }
  }

  const handleToggleRecord = useCallback(async () => {
    if (isRecording) {
      const blob = await stopRecording()
      if (!blob || !displayGreek) return

      setAnalyzing(true)
      setResult(null)
      setError(null)
      setQualityNotice(null)
      setShadowResult(null)
      try {
        const res = await api.analyzePronunciation(blob, displayGreek, displayIpa, selectedCat)

        // Mic-quality gate: a too-quiet / silent / clipped / too-short take is a
        // microphone problem, not a pronunciation problem. Ask for a retry
        // instead of showing an unfair score, and don't record an attempt.
        if (res.quality_ok === false) {
          setQualityNotice(res.quality?.message || 'That recording was hard to score — try again.')
          setResult(null)
          return
        }
        setQualityNotice(res.quality?.warnings?.length ? (res.quality.message || null) : null)

        setResult(res)
        setAttempts(a => a + 1)

        // Mastery: a passing score on this item unlocks harder material.
        if (res.score >= 80 && displayGreek) {
          setMastered(m => m.includes(displayGreek) ? m : [...m, displayGreek])
        }

        try {
          const conceptTag = 'a1.pronunciation.sound-rules'
          await api.recordCurriculumAttempt({
            greek: displayGreek,
            english: displayEng,
            concept_tag: conceptTag,
            concept_title: 'Modern Greek sound rules',
            level: 'A1',
            section_key: 'pronunciation',
            skill_type: 'pronunciation',
            user_answer: res.heard || '',
            correct_answer: displayGreek,
            score: res.score,
            pronunciation_score: res.score,
            phoneme_errors: res.errors || [],
            correction: res.heard_match === false ? 'Spoken text did not match the target.' : '',
            ai_feedback: res.feedback || '',
            provider: res.provider,
            model: res.model,
            mastered: res.score >= 85,
          })
          if (res.score < 75) {
            setCurriculumReview(await api.getRemediation({
              concept_tag: conceptTag,
              section_key: 'pronunciation',
              recent_mistake: res.feedback || 'Pronunciation needs a simpler sound-rule review.',
            }))
          } else {
            setCurriculumReview(null)
          }
        } catch {}

        // Fetch the richer LM coaching separately so the score shows instantly.
        if (res.feedback_pending) {
          setFeedbackLoading(true)
          api.getFeedback({
            word: displayGreek,
            user_phonemes: res.user_phonemes,
            reference_phonemes: res.reference_phonemes,
            language: 'Greek',
          })
            .then(fb => setResult(r => (r ? { ...r, feedback: fb.feedback, feedback_pending: false } : r)))
            .catch(() => {})
            .finally(() => setFeedbackLoading(false))
        }
      } catch (e) {
        setError(e.message)
      } finally {
        setAnalyzing(false)
      }
    } else {
      setResult(null)
      setCurriculumReview(null)
      setError(null)
      setQualityNotice(null)
      setShadowResult(null)
      await startRecording()
    }
  }, [isRecording, displayGreek, displayIpa, displayEng, selectedCat, startRecording, stopRecording])

  const nextWord = () => {
    setGenItem(null)
    setWordIndex(i => (i + 1) % words.length)
    setResult(null)
    setCurriculumReview(null)
    setError(null)
    setReferenceNotice(null)
    setQualityNotice(null)
    setShadowResult(null)
    setAttempts(0)
  }

  const prevWord = () => {
    setGenItem(null)
    setWordIndex(i => (i - 1 + words.length) % words.length)
    setResult(null)
    setCurriculumReview(null)
    setError(null)
    setReferenceNotice(null)
    setQualityNotice(null)
    setShadowResult(null)
    setAttempts(0)
  }

  const tryAgain = () => {
    setResult(null)
    setCurriculumReview(null)
    setError(null)
    setReferenceNotice(null)
    setQualityNotice(null)
    setShadowResult(null)
  }

  // Acoustic shadowing: score the take's *cadence* (timing/rhythm/pausing)
  // against a native reference, not just its phonemes. Reuses the recording the
  // learner just made so it's a single tap.
  const scoreCadence = async () => {
    if (!audioBlob || !displayGreek) return
    setShadowing(true)
    setShadowResult(null)
    try {
      const res = await api.shadowScore(audioBlob, displayGreek)
      setShadowResult(res)
    } catch (e) {
      setError(e.message || 'Cadence scoring is unavailable.')
    } finally {
      setShadowing(false)
    }
  }

  // "AI heard" replay: speak back what the recognizer understood, so the learner
  // can compare their intent against what actually came through.
  const playHeard = async () => {
    if (!result?.heard) return
    try {
      await playReferenceAudio({
        text: result.heard,
        itemId: `lab-heard:${result.heard}`,
        kind: 'word',
        sourcePage: 'pronunciation-lab',
      })
    } catch { /* ignore */ }
  }

  // Prefetch the reference audio in the background as the word changes so
  // "Hear reference" plays instantly.
  useEffect(() => { if (displayGreek) prefetchGreekReference(displayGreek) }, [displayGreek])

  const speakFeedback = async () => {
    if (!result?.feedback) return
    setSpeakingFb(true)
    try {
      const blob = await api.getTTS(result.feedback)
      if (blob) await playAudioBlob(blob)
    } catch { /* ignore */ }
    finally { setSpeakingFb(false) }
  }

  // The reference text is the SAME displayGreek used as the pronunciation
  // scoring target above, so "Hear Reference" always matches what is scored.
  const hearReference = async (slow = false) => {
    setError(null)
    setReferenceNotice(null)
    setReferencePlaying(true)
    try {
      const playback = await playReferenceAudio({
        text: displayGreek,
        itemId: `lab:${displayGreek}:${slow ? 'slow' : 'normal'}`,
        kind: 'word',
        slow,
        sourcePage: 'pronunciation-lab',
      })
      if (playback.engine === 'browser') {
        setReferenceNotice(
          `Local Piper Greek audio is not ready, so I used your browser voice (${playback.voice}). ` +
          'For the better Rapunzelina voice, install the piper CLI and add el_GR-rapunzelina-low.onnx.json next to the ONNX model.'
        )
      }
    } catch (e) {
      setError(e.message || 'Reference audio is unavailable.')
    } finally {
      setReferencePlaying(false)
    }
  }

  const scoreLabel = result
    ? result.score >= 85 ? 'Excellent!'
    : result.score >= 70 ? 'Good'
    : result.score >= 50 ? 'Keep Practicing'
    : 'Needs Work'
    : ''

  return (
    <div>
      <div className="anim-fade">
        <div className="page-title">Pronunciation Lab</div>
        <p className="page-subtitle">Φωνή — Your voice, analyzed at the phoneme level</p>
      </div>

      {permissionDenied && (
        <div className="alert alert-warn anim-fade" style={{ marginBottom: '1rem' }}>
          <span>🎤</span>
          <span>Microphone access denied. Please allow microphone access in your browser to use the pronunciation lab.</span>
        </div>
      )}

      {words.length === 0 && !useCustom && (
        <div className="alert alert-warn anim-fade" style={{ marginBottom: '1rem' }}>
          <span>⚠</span>
          <span>
            No vocabulary loaded — the backend may be offline. Start it with{' '}
            <code>uvicorn main:app --port 8000</code> from the <code>backend</code> folder,
            or click <strong>custom ✎</strong> above to type any Greek word.
          </span>
        </div>
      )}

      {referenceNotice && (
        <div className="alert alert-info anim-fade" style={{ marginBottom: '1rem' }}>
          <span>Audio</span>
          <span>{referenceNotice}</span>
        </div>
      )}

      {/* Category selector */}
      <div className="anim-fade anim-delay-1" style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap', marginBottom: '1.25rem', alignItems: 'center' }}>
        {CATEGORIES.map(cat => (
          <button
            key={cat}
            className={`category-pill${selectedCat === cat && !useCustom && !genItem ? ' selected' : ''}`}
            onClick={() => { setSelectedCat(cat); setWordIndex(0); setUseCustom(false); setGenItem(null); setMastered([]); setResult(null) }}
          >
            {cat}
          </button>
        ))}
        <button
          className={`category-pill${useCustom ? ' selected' : ''}`}
          onClick={() => { setUseCustom(c => !c); setGenItem(null) }}
        >
          custom ✎
        </button>
        <div style={{ marginLeft: 'auto', display: 'flex', gap: '0.4rem' }}>
          <button className="btn btn-ghost btn-sm" onClick={() => fetchNext(false)} disabled={genLoading || useCustom}>
            {genLoading ? <span className="loading-spinner" /> : '✦ New word'}
          </button>
          <button className="btn btn-ghost btn-sm" onClick={() => fetchNext(true)} disabled={genLoading || useCustom} title="A word inside a short sentence">
            ✦ In a sentence
          </button>
        </div>
      </div>

      {genItem && (
        <div className="alert alert-info anim-fade" style={{ marginBottom: '1rem' }}>
          <span>✦</span>
          <span>
            Fresh {genItem.sentence ? 'sentence' : 'word'} generated for <strong>{selectedCat}</strong>
            {mastered.length > 0 && ` · ${mastered.length} mastered this session`}
            {genItem.source === 'fallback' && ' · (offline pick — configure an AI provider for new words)'}
          </span>
        </div>
      )}

      {/* Main Lab Layout */}
      <div className="grid-lab anim-fade anim-delay-2">
        {/* Left: Word + Recording */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>

          {/* Word Display Card */}
          <div className="card card-gold" style={{ textAlign: 'center', padding: '2.5rem 2rem' }}>
            {useCustom ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', alignItems: 'center' }}>
                <input
                  className="input-field"
                  placeholder="Type any Greek word..."
                  value={customWord}
                  onChange={e => setCustomWord(e.target.value)}
                  style={{ textAlign: 'center', fontFamily: 'var(--font-display)', fontSize: '1.4rem', maxWidth: '300px' }}
                />
                <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.85rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
                  Enter any Greek word to practice
                </div>
              </div>
            ) : (
              <div>
                {/* Navigation */}
                {words.length > 1 && (
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
                    <button className="btn btn-ghost btn-sm" onClick={prevWord}>← Prev</button>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                      {wordIndex + 1} / {words.length}
                    </span>
                    <button className="btn btn-ghost btn-sm" onClick={nextWord}>Next →</button>
                  </div>
                )}

                <div className="greek-display">{displayGreek}</div>

                <div style={{ marginTop: '0.75rem', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                  <div className="transliteration">{displayTrans}</div>
                  <div className="ipa-display">/{displayIpa}/</div>
                  {displayEng && (
                    <div style={{ fontFamily: 'var(--font-body)', color: 'var(--text-secondary)', fontStyle: 'italic', marginTop: '0.25rem', fontSize: '1rem' }}>
                      "{displayEng}"
                    </div>
                  )}
                </div>

                {currentWord?.audio_note && (
                  <div style={{ marginTop: '1rem', padding: '0.5rem 0.75rem', background: 'var(--aegean-glow)', border: '1px solid rgba(14,165,233,0.2)', borderRadius: '6px', fontSize: '0.8rem', color: 'var(--aegean)', fontFamily: 'var(--font-body)', fontStyle: 'italic' }}>
                    💡 {currentWord.audio_note}
                  </div>
                )}
              </div>
            )}

            <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'center', marginTop: '1.25rem', flexWrap: 'wrap' }}>
              <button
                className="btn btn-ghost btn-sm"
                onClick={() => hearReference(false)}
                disabled={!displayGreek || referencePlaying}
              >
                {referencePlaying ? 'Playing...' : '♪ Hear Reference'}
              </button>
              <button
                className="btn btn-ghost btn-sm"
                onClick={() => hearReference(true)}
                disabled={!displayGreek || referencePlaying}
                title="Play the reference slowly, syllable by syllable"
              >
                🐢 Slow
              </button>
            </div>
          </div>

          {/* Waveform */}
          <div className="card" style={{ padding: '1rem' }}>
            <WaveformDisplay data={waveformData} isRecording={isRecording} />
            {isRecording && (
              <div style={{ textAlign: 'center', marginTop: '0.5rem', fontFamily: 'var(--font-mono)', fontSize: '0.65rem', color: 'var(--error)', letterSpacing: '0.1em' }}>
                ● REC {duration}s
              </div>
            )}
          </div>

          {/* Record Button */}
          <div className="record-btn-wrap">
            <button
              className={`record-btn${isRecording ? ' recording' : ''}`}
              onClick={handleToggleRecord}
              disabled={analyzing || (!displayGreek && !customWord)}
            >
              {analyzing ? (
                <div className="loading-spinner" />
              ) : isRecording ? (
                <span style={{ fontSize: '1.5rem' }}>◼</span>
              ) : (
                <span style={{ fontSize: '1.5rem', color: 'var(--gold)' }}>●</span>
              )}
            </button>
            <div className="record-btn-label">
              {analyzing ? 'Analyzing...' : isRecording ? 'Click to stop' : 'Click to record'}
            </div>
            {audioUrl && !isRecording && !analyzing && (
              <button className="btn btn-ghost btn-sm" onClick={() => playAudio()}>
                ▶ Replay
              </button>
            )}
          </div>

          {error && (
            <div className="alert alert-warn">
              <span>⚠</span>
              <span>{error}</span>
            </div>
          )}

          {qualityNotice && (
            <div className="alert alert-warn">
              <span>🎤</span>
              <span>{qualityNotice}</span>
            </div>
          )}
        </div>

        {/* Right: Results Panel */}
        <div role="status" aria-live="polite" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {result ? (
            <>
              {/* Sentence score: each word tinted by its score, tap a word to
                  see which sounds drifted + how to fix them, with the grade up top. */}
              <SentenceScore
                sentence={displayGreek}
                wordScores={result.word_scores || []}
                score={result.score}
                onReplay={audioUrl ? () => playAudio() : undefined}
                onReference={() => hearReference(false)}
              />

              {/* Slim context strip: what the recognizer heard + confidence. */}
              {(scoreLabel || (result.heard != null && result.heard !== '') || result.feedback_confidence === 'low' || attempts > 1) && (
                <div className="card" style={{ textAlign: 'center', padding: '0.9rem 1rem' }}>
                  <div style={{ fontFamily: 'var(--font-heading)', fontSize: '0.85rem', color: result.score >= 85 ? 'var(--success)' : result.score >= 60 ? 'var(--gold)' : 'var(--error)', letterSpacing: '0.08em' }}>
                    {scoreLabel}{attempts > 1 && <span style={{ color: 'var(--text-muted)', letterSpacing: 0, fontFamily: 'var(--font-mono)', fontSize: '0.65rem' }}> · attempt {attempts}</span>}
                  </div>
                  {result.heard != null && result.heard !== '' && (
                    <div style={{ marginTop: '0.4rem', fontFamily: 'var(--font-body)', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                      <span style={{ color: 'var(--text-muted)' }}>We heard: </span>
                      <span style={{ fontFamily: 'var(--font-display)', color: result.heard_match ? 'var(--success)' : 'var(--gold)' }}>
                        "{result.heard}"
                      </span>
                      {result.heard_match === false && (
                        <div style={{ fontSize: '0.72rem', color: 'var(--error)', marginTop: '0.2rem', fontStyle: 'italic' }}>
                          That didn't match the target — try again, a bit slower and closer to the mic.
                        </div>
                      )}
                    </div>
                  )}
                  {result.feedback_confidence === 'low' && (
                    <div style={{ marginTop: '0.4rem', fontSize: '0.72rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
                      I'm not fully sure I heard you clearly — try once more, a bit slower, before trusting this score.
                    </div>
                  )}
                </div>
              )}

              {/* Compare: you vs. AI vs. the correct way */}
              <div className="card">
                <div className="section-title">Compare</div>
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <button className="btn btn-ghost btn-sm" onClick={() => playAudio()} disabled={!audioUrl} title="Replay your recording">
                    🔊 You said it
                  </button>
                  <button className="btn btn-ghost btn-sm" onClick={playHeard} disabled={!result.heard} title="Hear what the recognizer understood">
                    👂 AI heard
                  </button>
                  <button className="btn btn-ghost btn-sm" onClick={() => hearReference(false)} disabled={referencePlaying} title="Hear the correct pronunciation">
                    ✅ Correct way
                  </button>
                  <button className="btn btn-ghost btn-sm" onClick={() => hearReference(true)} disabled={referencePlaying} title="Hear it slowly, syllable by syllable">
                    🐢 Slow
                  </button>
                  <button className="btn btn-ghost btn-sm" onClick={scoreCadence} disabled={shadowing || !audioBlob} title="Score your rhythm and timing against a native model">
                    {shadowing ? '🎯 …' : '🎯 Cadence'}
                  </button>
                </div>
                {result.heard && (
                  <div style={{ marginTop: '0.6rem', fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                    AI heard: <span style={{ fontFamily: 'var(--font-display)' }}>"{result.heard}"</span>
                  </div>
                )}
              </div>

              {/* Top fixes across the whole utterance (the focused word's own
                  issues live inside the sentence card above). */}
              {result.phoneme_issues?.length > 0 && (
                <div className="card">
                  <div className="section-title">Top fixes</div>
                  <ul style={{ margin: 0, paddingLeft: '1.1rem', display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
                    {result.phoneme_issues.map((p, i) => (
                      <li key={i} style={{ fontFamily: 'var(--font-body)', fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                        {p.detail}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Spoken stress (prosody) feedback */}
              {result.stress_coach?.audio_stress?.message && (
                <div className="card">
                  <div className="section-title">Stress</div>
                  <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'flex-start' }}>
                    <span style={{ fontSize: '1.1rem' }}>
                      {result.stress_coach.audio_stress.matches === true ? '✅'
                        : result.stress_coach.audio_stress.matches === false ? '🎯' : '🎤'}
                    </span>
                    <span style={{ fontFamily: 'var(--font-body)', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      {result.stress_coach.audio_stress.message}
                    </span>
                  </div>
                </div>
              )}

              {/* Acoustic shadowing: cadence vs native */}
              {shadowResult && (shadowResult.quality_ok === false ? (
                <div className="card">
                  <div className="section-title">Cadence vs native</div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                    {shadowResult.quality?.message || 'That take was hard to score for cadence — try again.'}
                  </div>
                </div>
              ) : (
                <div className="card">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                    <div className="section-title" style={{ margin: 0 }}>Cadence vs native</div>
                    <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.4rem', color: shadowResult.shadow_score >= 80 ? 'var(--success)' : shadowResult.shadow_score >= 60 ? 'var(--gold)' : 'var(--error)' }}>
                      {shadowResult.shadow_score}
                    </div>
                  </div>
                  {!shadowResult.reference_available && (
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontStyle: 'italic', marginBottom: '0.5rem' }}>
                      No native reference audio was available, so this reflects phoneme match only.
                    </div>
                  )}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.5rem' }}>
                    {[['Timing', shadowResult.timing_match], ['Rhythm', shadowResult.rhythm_match], ['Pauses', shadowResult.pause_match], ['Sounds', shadowResult.phoneme_match]].map(([label, val]) => (
                      <div key={label} style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                        <span style={{ width: 64, fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{label}</span>
                        <div style={{ flex: 1, height: 6, background: 'var(--bg-overlay)', borderRadius: 980 }}>
                          <div style={{ width: `${Math.max(0, Math.min(100, val || 0))}%`, height: '100%', borderRadius: 980, background: 'var(--aegean)' }} />
                        </div>
                        <span style={{ width: 28, textAlign: 'right', fontSize: '0.72rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>{val || 0}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}

              {/* Phoneme Analysis */}
              <div className="card">
                <div className="section-title">Phoneme Analysis</div>
                <PhonemeVisualizer
                  userPhonemes={result.user_phonemes}
                  refPhonemes={result.reference_phonemes}
                  alignment={result.alignment}
                />
                {result.errors?.length > 0 && (
                  <div style={{ marginTop: '1rem', padding: '0.75rem', background: 'var(--bg-overlay)', borderRadius: '6px' }}>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: 'var(--text-muted)', letterSpacing: '0.12em', textTransform: 'uppercase', marginBottom: '0.5rem' }}>
                      Errors ({result.errors.length})
                    </div>
                    {result.errors.slice(0, 5).map((e, i) => (
                      <div key={i} style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.2rem' }}>
                        <span style={{ color: 'var(--error)' }}>{e.produced || '∅'}</span>
                        <span style={{ color: 'var(--text-muted)' }}> → </span>
                        <span style={{ color: 'var(--success)' }}>{e.expected || '∅'}</span>
                        <span style={{ color: 'var(--text-muted)', marginLeft: '0.5rem', fontSize: '0.65rem' }}>({e.type})</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Coach Feedback */}
              <div className="feedback-box">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                  <div style={{ fontFamily: 'var(--font-heading)', fontSize: '0.65rem', letterSpacing: '0.15em', textTransform: 'uppercase', color: 'var(--gold)' }}>
                    Coach Feedback {feedbackLoading && <span style={{ textTransform: 'none', letterSpacing: 0, color: 'var(--text-muted)' }}>· thinking…</span>}
                  </div>
                  <button className="btn btn-ghost btn-sm" onClick={speakFeedback} disabled={speakingFb || feedbackLoading} title="Hear the feedback">
                    {speakingFb ? '🔊 …' : '🔊 Hear'}
                  </button>
                </div>
                <div className="feedback-text">{result.feedback}</div>
              </div>

              {curriculumReview?.items?.length > 0 && (
                <div className="feedback-box">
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

              {/* Actions */}
              <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
                <button className="btn btn-secondary" onClick={tryAgain} style={{ flex: 1, minWidth: 110 }}>
                  ↺ Try Again
                </button>
                {!useCustom && (
                  <button className="btn btn-ghost" onClick={nextWord} style={{ flex: 1, minWidth: 110 }}>
                    Next →
                  </button>
                )}
                <button
                  className={`btn ${result.score >= 80 ? 'btn-primary' : 'btn-aegean'}`}
                  onClick={() => fetchNext(false)}
                  disabled={genLoading}
                  style={{ flex: 1, minWidth: 130 }}
                  title="Generate a fresh, harder item"
                >
                  {genLoading ? <span className="loading-spinner" /> : (result.score >= 80 ? '✦ Harder →' : '✦ New word')}
                </button>
              </div>
            </>
          ) : (
            <div className="card" style={{ textAlign: 'center', padding: '3rem 2rem', color: 'var(--text-muted)' }}>
              <div style={{ fontSize: '3rem', marginBottom: '1rem', opacity: 0.3 }}>◉</div>
              <div style={{ fontFamily: 'var(--font-heading)', fontSize: '0.85rem', letterSpacing: '0.08em', marginBottom: '0.5rem' }}>
                Results Appear Here
              </div>
              <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.85rem', fontStyle: 'italic' }}>
                Click the record button, say the word, then stop recording.
              </div>
              <div style={{ marginTop: '2rem', display: 'flex', flexDirection: 'column', gap: '0.5rem', alignItems: 'center' }}>
                {[
                  ['◉', 'Real phoneme extraction via Wav2Vec2'],
                  ['↔', 'Needleman-Wunsch phoneme alignment'],
                  ['◈', 'GOP-style pronunciation scoring'],
                  ['❝', 'LLM coaching via LM Studio or DeepSeek'],
                  ['♪', 'Spoken feedback via Kokoro TTS'],
                ].map(([icon, text]) => (
                  <div key={text} style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', opacity: 0.5 }}>
                    <span style={{ color: 'var(--gold)', fontSize: '0.9rem' }}>{icon}</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.65rem', letterSpacing: '0.05em' }}>{text}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
