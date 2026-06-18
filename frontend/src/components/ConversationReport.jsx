import ScoreRing from './ScoreRing'
import PlayButton from './PlayButton'
import { usePlayback } from '../hooks/usePlayback'

function Metric({ label, value, suffix = '%' }) {
  return (
    <div style={{ textAlign: 'center', padding: '0.6rem 1rem', background: 'var(--bg-base)', borderRadius: 'var(--radius-md)', minWidth: 110 }}>
      <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)' }}>
        {value || value === 0 ? value : '—'}{(value || value === 0) && typeof value === 'number' ? suffix : ''}
      </div>
      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{label}</div>
    </div>
  )
}

/**
 * Deep end-of-conversation report: scores, Modern-Greek analysis, grammar
 * corrections, targets, full transcript, and the Obsidian save location.
 */
export default function ConversationReport({ conversation }) {
  const r = conversation?.report || {}
  const turns = conversation?.turns || []
  const pron = conversation?.overall_score || r.overall_pronunciation || 0
  const scored = turns.filter(t => t.role === 'user' && t.pron_score != null)
  const playback = usePlayback()

  return (
    <div className="anim-fade">
      <div className="report-grid">
        <div className="fcard tone-lav" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.75rem' }}>
          <ScoreRing score={pron} animate />
          <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>Προφορά / Pronunciation</div>
          <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textAlign: 'center' }}>
            {scored.length} scored {scored.length === 1 ? 'turn' : 'turns'}
          </div>
        </div>

        <div className="fcard">
          <div className="section-title">Σύνοψη / Summary</div>
          <p style={{ color: 'var(--text-primary)', lineHeight: 1.6 }}>{r.summary_el}</p>
          {r.summary_en && <p style={{ color: 'var(--text-muted)', lineHeight: 1.6, marginTop: 6 }}>{r.summary_en}</p>}

          <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', marginTop: '1rem' }}>
            <Metric label="Σύνταξη / Structure" value={r.sentence_structure_score} />
            <Metric label="Γραμματική / Grammar" value={r.grammar_score} />
            <Metric label="Λεξιλόγιο / Vocab" value={r.vocabulary_range} suffix="" />
          </div>

          {r.strengths?.length > 0 && (<>
            <div style={{ fontWeight: 600, margin: '1rem 0 0.5rem' }}>Δυνατά σημεία / Strengths</div>
            <ul className="report-list good">{r.strengths.map((s, i) => <li key={i}>✓ {s}</li>)}</ul>
          </>)}
          {r.weaknesses?.length > 0 && (<>
            <div style={{ fontWeight: 600, margin: '1rem 0 0.5rem' }}>Προς βελτίωση / To improve</div>
            <ul className="report-list bad">{r.weaknesses.map((s, i) => <li key={i}>→ {s}</li>)}</ul>
          </>)}
        </div>
      </div>

      {r.grammar_corrections?.length > 0 && (
        <div className="fcard tone-warn" style={{ marginTop: '1.4rem' }}>
          <div className="section-title">Διορθώσεις / Sentence corrections</div>
          <div>
            {r.grammar_corrections.map((c, i) => (
              <div className="diff-row" key={i}>
                <span className="diff-said">{c.said}</span>
                <span className="diff-arrow" aria-hidden="true">→</span>
                <span className="diff-better">{c.better}</span>
                {c.why && <span className="diff-why">{c.why}</span>}
              </div>
            ))}
          </div>
        </div>
      )}

      {(r.phrasing_notes?.length > 0 || r.targets?.length > 0) && (
        <div className="report-grid" style={{ marginTop: '1.4rem' }}>
          {r.targets?.length > 0 && (
            <div className="fcard">
              <div className="section-title">Στόχοι / Next targets</div>
              <ul className="report-list fix">{r.targets.map((s, i) => <li key={i}>◎ {s}</li>)}</ul>
            </div>
          )}
          {r.phrasing_notes?.length > 0 && (
            <div className="fcard">
              <div className="section-title">Φράσεις / Phrasing</div>
              <ul className="report-list fix">{r.phrasing_notes.map((s, i) => <li key={i}>＂ {s}</li>)}</ul>
            </div>
          )}
        </div>
      )}

      <div className="fcard" style={{ marginTop: '1.4rem' }}>
        <div className="section-title">Μεταγραφή / Full transcript</div>
        <div className="report-transcript">
          {turns.map((t, i) => (
            <div key={i} style={{ display: 'flex', gap: '0.75rem', alignItems: 'baseline' }}>
              <span style={{ flexShrink: 0, width: 56, fontSize: '0.78rem', fontWeight: 600, color: t.role === 'user' ? 'var(--gold)' : 'var(--aegean)' }}>
                {t.role === 'user' ? 'Εσύ' : (conversation.persona || 'Eleni')}
              </span>
              <span style={{ color: 'var(--text-primary)' }}>
                {t.text_el}
                {t.text_en && <span style={{ color: 'var(--text-muted)' }}> — {t.text_en}</span>}
                {t.role === 'user' && t.pron_score != null && (
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}> ({Math.round(t.pron_score)}%)</span>
                )}
              </span>
              {/* Replay speaks the Greek line only (text_el), never the English gloss. */}
              {t.role === 'bot' && t.text_el && (
                <PlayButton
                  playback={playback}
                  text={t.text_el}
                  itemId={`report-turn:${i}`}
                  kind="bot_reply"
                  sourcePage="conversation-report"
                  label="♪"
                  loadingLabel="…"
                  playingLabel="♪"
                  style={{ flexShrink: 0, padding: '0.1rem 0.4rem', fontSize: '0.7rem' }}
                />
              )}
            </div>
          ))}
        </div>
      </div>

      {conversation?.obsidian_path && (
        <div className="alert alert-success" style={{ marginTop: '1.4rem' }}>
          <span>📝</span>
          <span>Saved to Obsidian: <code>{conversation.obsidian_path}</code> — with a copy-paste prompt for a stronger model and an empty section for its analysis. Your <strong>Learner Profile</strong> note was updated too.</span>
        </div>
      )}
    </div>
  )
}
