import { useEffect, useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import { useAudio } from '../hooks/useAudio'
import { speakConversation, stopAllPlayback } from '../utils/speech'
import PlayButton from '../components/kit/PlayButton'
import Ring from '../components/kit/Ring'
import Waveform from '../components/kit/Waveform'

export default function Talk() {
  const [scenarios, setScenarios] = useState(null)
  const [convo, setConvo] = useState(null)
  const [scenario, setScenario] = useState(null)
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [report, setReport] = useState(null)
  const [genReq, setGenReq] = useState('')
  const [generating, setGenerating] = useState(false)
  const { isRecording, waveformData, startRecording, stopRecording } = useAudio()
  const chatRef = useRef(null)
  const lastSpoken = useRef(null)

  useEffect(() => { api.conversationScenarios().then(setScenarios).catch(() => setScenarios([])) }, [])

  // Auto-scroll + auto-speak the newest bot line.
  useEffect(() => {
    if (!convo) return
    chatRef.current?.scrollTo({ top: chatRef.current.scrollHeight, behavior: 'smooth' })
    const turns = convo.turns || []
    const lastBot = [...turns].reverse().find((t) => t.role === 'bot')
    if (lastBot && lastBot.text_el && lastBot.text_el !== lastSpoken.current) {
      lastSpoken.current = lastBot.text_el
      speakConversation(lastBot.text_el, null, { engine: 'piper' })
    }
  }, [convo])

  useEffect(() => () => stopAllPlayback(), [])

  const start = async (scn) => {
    try {
      const res = await api.startConversation({ scenario_id: scn.id })
      setScenario(res.scenario); setConvo(res.conversation); setReport(null); lastSpoken.current = null
    } catch { /* noop */ }
  }

  const generate = async () => {
    setGenerating(true)
    try {
      const made = await api.generateScenarios({ count: 3, request: genReq.trim() })
      setScenarios((s) => [...(made || []), ...(s || [])])
      setGenReq('')
    } catch { /* noop */ } finally { setGenerating(false) }
  }

  const send = async ({ audioBlob, textVal } = {}) => {
    if (!convo || sending) return
    if (!audioBlob && !textVal) return
    setSending(true)
    stopAllPlayback()
    try {
      const res = await api.conversationTurn(convo.id, { audioBlob, text: textVal })
      setConvo(res.conversation)
      setText('')
    } catch { /* noop */ } finally { setSending(false) }
  }

  const toggleMic = async () => {
    if (isRecording) {
      const blob = await stopRecording()
      if (blob) send({ audioBlob: blob })
    } else {
      stopAllPlayback()
      startRecording()
    }
  }

  const finish = async () => {
    if (!convo) return
    try { setReport(await api.finishConversation(convo.id)) } catch { /* noop */ }
  }

  // ---- scenario picker --------------------------------------------------------
  if (!convo) {
    return (
      <div>
        <div className="phead">
          <div>
            <div className="eyebrow">Conversation · Συνομιλία</div>
            <h1>Talk your way <span style={{ color: 'var(--terra)' }}>through</span></h1>
            <p className="sub">Pick a scene and hold a real Greek conversation. Speak or type — Ελένη replies, and your pronunciation is scored at the end.</p>
          </div>
        </div>

        <div className="card" style={{ marginBottom: '1.2rem' }}>
          <div className="card-eyebrow">Conjure a scene</div>
          <div className="field" style={{ marginTop: 0 }}>
            <input value={genReq} onChange={(e) => setGenReq(e.target.value)} placeholder="e.g. booking a ferry to Naxos, ordering souvlaki…"
              onKeyDown={(e) => e.key === 'Enter' && generate()} />
            <button className="btn btn-primary btn-sm" onClick={generate} disabled={generating}>{generating ? '…' : '✦ Generate'}</button>
          </div>
        </div>

        {scenarios == null ? <div className="spinner" /> : (
          <div className="grid cols-3">
            {scenarios.length === 0 && <div className="empty"><div className="big">✺</div>No scenes yet — generate one above.</div>}
            {scenarios.map((s) => (
              <button key={s.id} className="card scenario-card" style={{ textAlign: 'left' }} onClick={() => start(s)}>
                <div className="spread">
                  <span className="tag-level">{s.level || 'A1'}</span>
                  <span className="chip">{s.category || 'general'}</span>
                </div>
                <h3 className="headline" style={{ fontSize: '1.25rem', marginTop: 12 }}>{s.title}</h3>
                <p className="muted" style={{ marginTop: 6, fontSize: '0.9rem' }}>{s.description}</p>
                {s.opening_line_el && <div className="greek" style={{ marginTop: 10, color: 'var(--aegean)' }}>“{s.opening_line_el}”</div>}
                <div className="row" style={{ marginTop: 12 }}>
                  <span className="avatar" style={{ width: 30, height: 30, fontSize: '0.95rem' }} aria-hidden="true">{(s.persona || 'Ε')[0]}</span>
                  <span className="muted" style={{ fontSize: '0.82rem' }}>with {s.persona || 'Eleni'}</span>
                  <span className="btn btn-primary btn-sm" style={{ marginLeft: 'auto' }}>Start →</span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
    )
  }

  // ---- active conversation ----------------------------------------------------
  const turns = convo.turns || []
  return (
    <div>
      <div className="spread" style={{ marginBottom: '1rem' }}>
        <div>
          <div className="eyebrow">{scenario?.title || convo.scenario_title}</div>
          <h1 className="headline" style={{ fontSize: '1.7rem' }}>with {scenario?.persona || convo.persona || 'Eleni'}</h1>
        </div>
        <div className="row">
          <button className="btn btn-ghost btn-sm" onClick={() => { stopAllPlayback(); setConvo(null) }}>← Scenes</button>
          <button className="btn btn-gold btn-sm" onClick={finish}>Finish & score</button>
        </div>
      </div>

      <div className="card" style={{ padding: '1rem 1.2rem' }}>
        <div ref={chatRef} className="chat" style={{ maxHeight: '52vh', overflowY: 'auto' }}>
          {turns.map((t, i) => (
            <div key={i} className={`bubble ${t.role === 'bot' ? 'bot' : 'me'}`}>
              <div className="greek">{t.text_el}</div>
              {t.text_en && <div className="en">{t.text_en}</div>}
              <div className="row" style={{ marginTop: 6, gap: '0.5rem' }}>
                {t.role === 'bot' && <PlayButton text={t.text_el} itemId={`turn-${i}`} label="" className="btn btn-ghost btn-sm" />}
                {t.role === 'user' && t.pron_score != null && <span className="chip">{Math.round(t.pron_score)}%</span>}
              </div>
            </div>
          ))}
          {sending && <div className="bubble bot"><span className="muted">…</span></div>}
        </div>

        {isRecording && <div style={{ margin: '0.8rem 0' }}><Waveform data={waveformData} /></div>}

        <div className="meander" style={{ margin: '0.9rem 0' }} />
        <div className="field" style={{ marginTop: 0 }}>
          <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Type in Greek…"
            onKeyDown={(e) => e.key === 'Enter' && send({ textVal: text.trim() })} disabled={sending} />
          <button className="btn btn-ink btn-sm" disabled={!text.trim() || sending} onClick={() => send({ textVal: text.trim() })}>Send</button>
          <button className={`btn btn-sm ${isRecording ? 'btn-primary' : 'btn-gold'}`} onClick={toggleMic} disabled={sending}
            title="Push to talk">{isRecording ? '■ Stop' : '🎙 Talk'}</button>
        </div>
      </div>

      <AnimatePresence>
        {report && (
          <motion.div className="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onMouseDown={(e) => { if (e.target === e.currentTarget) setReport(null) }}>
            <motion.div className="sheet" initial={{ y: 16, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 12, opacity: 0 }}
              transition={{ duration: 0.18 }} style={{ textAlign: 'center' }}>
              <div className="card-eyebrow">Conversation report</div>
              <Ring value={Math.round(report.overall_pronunciation ?? report.overall ?? 0)} size={132} stroke={11}>
                <div className="ring-num">{Math.round(report.overall_pronunciation ?? report.overall ?? 0)}%</div>
              </Ring>
              <h2 className="greek" style={{ fontSize: '1.8rem', marginTop: 12 }}>Μπράβο!</h2>
              {report.summary && <p className="muted" style={{ marginTop: 6 }}>{report.summary}</p>}
              {Array.isArray(report.tips) && report.tips.length > 0 && (
                <div style={{ textAlign: 'left', marginTop: 16 }}>
                  {report.tips.slice(0, 4).map((tip, i) => (
                    <div className="lrow" key={i}><span className="lead">→</span><span>{tip}</span></div>
                  ))}
                </div>
              )}
              <div className="row" style={{ justifyContent: 'center', marginTop: 20, gap: '0.6rem' }}>
                <button className="btn btn-ghost" onClick={() => { setReport(null); setConvo(null) }}>Back to scenes</button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
