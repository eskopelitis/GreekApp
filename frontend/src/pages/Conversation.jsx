import { useEffect, useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import { useConversationMic } from '../hooks/useConversationMic'
import { useAudio } from '../hooks/useAudio'
import { speakConversation } from '../utils/speech'
import Avatar from '../components/Avatar'
import ChatBubble from '../components/ChatBubble'
import ConversationReport from '../components/ConversationReport'
import WaveformDisplay from '../components/WaveformDisplay'

export default function Conversation() {
  const [view, setView] = useState('picker')          // picker | chat | report
  const [scenarios, setScenarios] = useState([])
  const [request, setRequest] = useState('')
  const [convo, setConvo] = useState(null)
  const [avatarState, setAvatarState] = useState('idle')
  const [botLevel, setBotLevel] = useState(0)
  const [typed, setTyped] = useState('')
  const [status, setStatus] = useState('')
  const [handsFree, setHandsFree] = useState(false)
  const [busy, setBusy] = useState({ scen: false, start: false, send: false, finish: false })
  const [curriculumReview, setCurriculumReview] = useState(null)

  const chatEndRef = useRef(null)
  const botCtrlRef = useRef(null)        // current bot playback control (for barge-in)
  const busyRef = useRef(false)          // a turn is being processed
  const bargeGuardRef = useRef(0)        // ignore mic onset until this time (echo guard)
  const handsFreeRef = useRef(handsFree)
  const convoRef = useRef(null)
  handsFreeRef.current = handsFree
  convoRef.current = convo

  // ── Live mic with VAD + barge-in ─────────────────────────
  const onSpeechStart = () => {
    if (!handsFreeRef.current) return
    if (performance.now() < bargeGuardRef.current) return   // ignore bot echo right after it starts
    if (botCtrlRef.current) {                                // barge-in: cut the bot off
      botCtrlRef.current.stop()
      botCtrlRef.current = null
      setBotLevel(0)
    }
    setAvatarState('listening')
  }
  const onUtterance = (blob) => {
    if (handsFreeRef.current && !busyRef.current) sendTurn({ audioBlob: blob })
  }
  const mic = useConversationMic({ onUtterance, onSpeechStart })
  const pushAudio = useAudio()

  const setFlag = (k, v) => setBusy(b => ({ ...b, [k]: v }))

  useEffect(() => { api.conversationScenarios().then(setScenarios).catch(() => {}) }, [])
  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [convo?.turns?.length])
  useEffect(() => () => {
    botCtrlRef.current?.stop?.()
    mic.stop()
    if (pushAudio.isRecording) { try { pushAudio.stopRecording() } catch { /* noop */ } }
  }, [])   // cleanup on unmount

  const lastBotLine = (c) => {
    const bots = (c?.turns || []).filter(t => t.role === 'bot')
    return bots.length ? bots[bots.length - 1].text_el : ''
  }

  // Play a bot line with real-time lip-sync; allow barge-in while it speaks.
  const playBot = async (text) => {
    if (!text) { if (handsFreeRef.current) mic.setPaused(false); return }
    botCtrlRef.current?.stop?.()
    setAvatarState('speaking')
    if (handsFreeRef.current) {
      bargeGuardRef.current = performance.now() + 600   // brief guard against echo
      mic.setPaused(false)                              // listen during speech → barge-in
    }
    const ctrl = await speakConversation(text, setBotLevel)
    botCtrlRef.current = ctrl
    await ctrl.done
    botCtrlRef.current = null
    setBotLevel(0)
    setAvatarState(handsFreeRef.current ? 'listening' : 'idle')
  }

  const begin = async (payload) => {
    setFlag('start', true); setStatus('')
    try {
      const data = await api.startConversation(payload)
      setConvo(data.conversation)
      setView('chat')
      if (handsFreeRef.current) await mic.start()
      playBot(lastBotLine(data.conversation))
    } catch (e) { setStatus(e.message || 'Could not start the conversation.') }
    finally { setFlag('start', false) }
  }

  const toggleHandsFree = async (checked) => {
    setHandsFree(checked)
    if (checked) {
      if (pushAudio.isRecording) {
        try { await pushAudio.stopRecording() } catch { /* discard */ }
      }
      await mic.start()
      mic.setPaused(false)
      setAvatarState('listening')
    } else {
      mic.setPaused(true)
      if (avatarState === 'listening') setAvatarState('idle')
    }
  }

  const sendTurn = async ({ audioBlob, text }) => {
    const c = convoRef.current
    if (!c || busyRef.current) return
    busyRef.current = true
    setFlag('send', true)
    mic.setPaused(true)                 // don't capture while we process
    setAvatarState('thinking')
    setStatus('')
    try {
      const data = await api.conversationTurn(c.id, { audioBlob, text })
      setConvo(data.conversation)
      setTyped('')
      await playBot(data.bot?.text_el)
    } catch (e) {
      setStatus(e.message || 'Could not send your turn.')
      setAvatarState('idle')
      if (handsFreeRef.current) mic.setPaused(false)
    } finally {
      busyRef.current = false
      setFlag('send', false)
    }
  }

  const togglePushTalk = async () => {
    if (busyRef.current) return
    if (botCtrlRef.current) { botCtrlRef.current.stop(); botCtrlRef.current = null; setBotLevel(0) }
    if (pushAudio.isRecording) {
      setAvatarState('thinking')
      const blob = await pushAudio.stopRecording()
      if (blob) sendTurn({ audioBlob: blob })
      else setAvatarState('idle')
      return
    }
    setStatus('')
    setAvatarState('listening')
    await pushAudio.startRecording()
  }

  // Tap the face: hands-free = nudge listening; push-to-talk = start/stop one turn.
  const tapFace = () => {
    if (handsFreeRef.current) {
      if (busyRef.current) return
      if (botCtrlRef.current) { botCtrlRef.current.stop(); botCtrlRef.current = null; setBotLevel(0) }
      if (!mic.listening) mic.start()
      mic.setPaused(false)
      setAvatarState('listening')
      return
    }
    togglePushTalk()
  }

  const pushLevel = pushAudio.waveformData?.length
    ? Math.min(1, Math.sqrt(pushAudio.waveformData.reduce((sum, v) => sum + v * v, 0) / pushAudio.waveformData.length) * 3.2)
    : 0

  const cancelPushTalk = () => {
    if (!pushAudio.isRecording) return
    try { pushAudio.stopRecording() } catch { /* noop */ }
    setAvatarState('idle')
  }

  const finish = async () => {
    setFlag('finish', true)
    botCtrlRef.current?.stop?.()
    mic.stop()
    if (pushAudio.isRecording) {
      try { await pushAudio.stopRecording() } catch { /* discard */ }
    }
    try {
      const data = await api.finishConversation(convoRef.current.id)
      setConvo(data)
      try {
        const score = Number(data.overall_score || data.report?.overall_pronunciation || data.report?.overall || 0)
        const conceptTag = 'a1.speaking.short-roleplay'
        await api.recordCurriculumAttempt({
          greek: data.scenario_title || 'Conversation',
          english: data.persona || '',
          concept_tag: conceptTag,
          concept_title: 'Short role-play replies',
          level: 'A1',
          section_key: 'speaking',
          skill_type: 'speaking',
          user_answer: 'completed conversation',
          correct_answer: 'short role-play replies',
          score,
          pronunciation_score: score,
          ai_feedback: 'Conversation completed and scored.',
          provider: data.report?.source || 'fallback',
          mastered: score >= 85,
        })
        if (score < 75) {
          setCurriculumReview(await api.getRemediation({
            concept_tag: conceptTag,
            section_key: 'speaking',
            recent_mistake: 'Conversation score needs simpler follow-up replies.',
          }))
        } else {
          setCurriculumReview(null)
        }
      } catch {}
      setView('report')
    } catch (e) { setStatus(e.message || 'Could not finish.') }
    finally { setFlag('finish', false) }
  }

  const reset = () => {
    botCtrlRef.current?.stop?.(); mic.stop()
    if (pushAudio.isRecording) { try { pushAudio.stopRecording() } catch { /* noop */ } }
    setConvo(null); setView('picker'); setStatus(''); setAvatarState('idle'); setBotLevel(0); setCurriculumReview(null)
    api.conversationScenarios().then(setScenarios).catch(() => {})
  }

  const generateScenarios = async () => {
    setFlag('scen', true)
    try {
      const fresh = await api.generateScenarios({ count: 3, request })
      setScenarios(s => [...fresh, ...s])
    } catch (e) { setStatus(e.message || 'Could not generate scenarios.') }
    finally { setFlag('scen', false) }
  }

  // Avatar reacts to bot audio while speaking, to your mic while listening.
  const liveLevel = avatarState === 'speaking' ? botLevel
    : pushAudio.isRecording ? pushLevel
    : (handsFree && mic.listening && !busy.send) ? mic.level : null

  return (
    <div>
      <div className="dash-head" style={{ marginBottom: '1.25rem' }}>
        <div>
          <div className="fcard-eyebrow" style={{ marginBottom: 2 }}>Conversation · Συνομιλία</div>
          <h1 className="dash-hello">Just talk — it listens &amp; replies</h1>
          <div className="dash-sub">Speak naturally; get a scored report, corrections, and a repair plan.</div>
        </div>
      </div>

      {mic.permissionDenied && (
        <div className="alert alert-warn anim-fade" style={{ marginBottom: '1rem' }}>
          <span>🎙</span><span>Microphone blocked — allow it to speak, or type your turns.</span>
        </div>
      )}
      {status && (
        <div className="alert alert-info anim-fade" style={{ marginBottom: '1rem' }}>
          <span>ℹ</span><span>{status}</span>
        </div>
      )}

      <AnimatePresence mode="wait">
        {/* ── Scenario picker ─────────────────────────────── */}
        {view === 'picker' && (
          <motion.div key="picker" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <div className="fcard" style={{ marginBottom: '1.6rem', display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
              <Avatar state="idle" size={96} />
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 600, fontSize: '1.1rem', marginBottom: 4 }}>What do you want to practise?</div>
                <div style={{ color: 'var(--text-secondary)', fontSize: '0.92rem', marginBottom: 12 }}>
                  Type a situation and jump straight in, or pick a scenario below.
                </div>
                <div className="home-answer-row" style={{ maxWidth: 'none' }}>
                  <input className="input-field" placeholder="e.g. ordering coffee, meeting my partner's parents…"
                    value={request} onChange={e => setRequest(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && request.trim() && begin({ request })} />
                  <button className="btn btn-primary" disabled={!request.trim() || busy.start}
                    onClick={() => begin({ request })}>
                    {busy.start ? <span className="loading-spinner" /> : 'Start →'}
                  </button>
                </div>
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <div className="section-title" style={{ margin: 0 }}>Pick a scenario</div>
              <button className="btn btn-ghost btn-sm" onClick={generateScenarios} disabled={busy.scen}>
                {busy.scen ? <span className="loading-spinner" /> : '✦ Generate more'}
              </button>
            </div>

            {scenarios.length === 0 ? (
              <div className="card" style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2.5rem' }}>
                No scenarios yet — tap <strong>Generate more</strong> to create some.
              </div>
            ) : (
              <div className="scenario-grid">
                {scenarios.map(s => (
                  <motion.button key={s.id} className="scenario-card" whileHover={{ y: -4 }}
                    onClick={() => begin({ scenario_id: s.id })} disabled={busy.start}>
                    <h3>{s.title}</h3>
                    <p>{s.description}</p>
                    <div className="scenario-meta">
                      <span className="scenario-badge">{s.level}</span>
                      <span className="scenario-persona">with {s.persona}</span>
                      {s.completed && <span className="scenario-done">· done</span>}
                    </div>
                  </motion.button>
                ))}
              </div>
            )}
          </motion.div>
        )}

        {/* ── Live chat ───────────────────────────────────── */}
        {view === 'chat' && convo && (
          <motion.div key="chat" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            {/* toolbar */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
              <div style={{ fontWeight: 600 }}>{convo.persona || 'Eleni'} · <span style={{ color: 'var(--text-muted)', fontWeight: 400 }}>{convo.scenario_title}</span></div>
              <div style={{ marginLeft: 'auto', display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <label style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', display: 'flex', gap: 4, alignItems: 'center' }}>
                  <input type="checkbox" checked={handsFree} onChange={e => toggleHandsFree(e.target.checked)} /> Hands-free
                </label>
                <button className="btn btn-secondary btn-sm" onClick={finish} disabled={busy.finish}>
                  {busy.finish ? <span className="loading-spinner" /> : '✓ Finish'}
                </button>
              </div>
            </div>

            {/* big centered face */}
            <div className="fcard" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.9rem', padding: '2rem' }}>
              <button onClick={tapFace} title={handsFree ? 'Listening hands-free' : pushAudio.isRecording ? 'Tap to send' : 'Tap to talk'}
                style={{ background: 'none', border: 'none', cursor: 'pointer' }}>
                <Avatar state={avatarState} size={200} level={liveLevel} />
              </button>
              <div style={{ minHeight: 56, textAlign: 'center', maxWidth: 640 }}>
                <div style={{ fontSize: '1.4rem', fontWeight: 600, color: 'var(--text-primary)', letterSpacing: '-0.02em' }}>
                  {lastBotLine(convo)}
                </div>
                {(() => {
                  const lastBot = [...(convo.turns || [])].reverse().find(t => t.role === 'bot')
                  return lastBot?.text_en ? <div style={{ color: 'var(--text-muted)', marginTop: 4 }}>{lastBot.text_en}</div> : null
                })()}
              </div>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                {busy.send ? 'Σκέφτομαι… (thinking)'
                  : avatarState === 'speaking' ? 'Μιλάω…'
                  : pushAudio.isRecording ? `Σε ακούω… tap again to send (${pushAudio.duration}s)`
                  : avatarState === 'listening' ? 'Σε ακούω… (listening — just talk)'
                  : handsFree ? 'Ready — start talking' : 'Tap the face or mic to talk'}
              </div>
              {/* live mic meter */}
              <div style={{ width: 180, height: 4, background: 'var(--bg-overlay)', borderRadius: 2, overflow: 'hidden' }}>
                <div style={{ height: '100%', width: `${Math.round((avatarState === 'speaking' ? botLevel : pushAudio.isRecording ? pushLevel : mic.level) * 100)}%`, background: 'var(--gold)', transition: 'width 0.06s linear' }} />
              </div>
              {!handsFree && (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.75rem', width: 'min(520px, 100%)' }}>
                  {pushAudio.isRecording && <WaveformDisplay data={pushAudio.waveformData} isRecording height={56} />}
                  <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', justifyContent: 'center' }}>
                    <button
                      className={`btn ${pushAudio.isRecording ? 'btn-secondary' : 'btn-primary'}`}
                      onClick={togglePushTalk}
                      disabled={busy.send || busy.finish}
                    >
                      {pushAudio.isRecording ? '■ Send my turn' : '● Push to talk'}
                    </button>
                    {pushAudio.isRecording && (
                      <button className="btn btn-ghost" onClick={cancelPushTalk}>
                        Cancel
                      </button>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* type fallback */}
            <div className="chat-composer" style={{ borderTop: 'none', marginTop: '0.5rem' }}>
              <input className="input-field" placeholder="…or type your reply in Greek"
                value={typed} onChange={e => setTyped(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && typed.trim() && sendTurn({ text: typed.trim() })}
                disabled={busy.send} />
              <button className="btn btn-primary" disabled={!typed.trim() || busy.send}
                onClick={() => sendTurn({ text: typed.trim() })}>Send</button>
            </div>

            {/* transcript (secondary) */}
            <details style={{ marginTop: '1rem' }}>
              <summary style={{ cursor: 'pointer', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                Transcript ({convo.turns?.length || 0})
              </summary>
              <div className="chat-window" style={{ maxHeight: '40vh' }}>
                {convo.turns.map((t, i) => <ChatBubble key={i} turn={t} />)}
                <div ref={chatEndRef} />
              </div>
            </details>
          </motion.div>
        )}

        {/* ── Report ──────────────────────────────────────── */}
        {view === 'report' && convo && (
          <motion.div key="report" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <ConversationReport conversation={convo} />
            {curriculumReview?.items?.length > 0 && (
              <div className="fcard tone-warn" style={{ marginTop: '1rem' }}>
                <div className="section-title">Repair recommendation</div>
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
            <div style={{ display: 'flex', gap: '0.75rem', marginTop: '1.4rem' }}>
              <button className="btn btn-primary" onClick={reset}>New conversation</button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
