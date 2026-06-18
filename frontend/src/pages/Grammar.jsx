import { useState, useEffect } from 'react'
import api from '../api'
import PlayButton from '../components/PlayButton'
import { usePlayback } from '../hooks/usePlayback'

/** Inline "hear this Greek example" button — speaks the Greek, never the English. */
function ExampleAudio({ playback, text, kind = 'grammar_example' }) {
  if (!text) return null
  return (
    <PlayButton
      playback={playback}
      text={text}
      itemId={`grammar:${kind}:${text}`}
      kind={kind}
      sourcePage="grammar"
      title={`Hear ${text}`}
      label="♪"
      loadingLabel="…"
      playingLabel="♪"
      className="btn btn-ghost btn-sm"
      style={{ marginLeft: '0.4rem', padding: '0.1rem 0.4rem', fontSize: '0.7rem', verticalAlign: 'middle' }}
    />
  )
}

function ParadigmTable({ title, headers, rows, note }) {
  return (
    <div className="card" style={{ marginBottom: '1rem' }}>
      {title && <div className="section-title">{title}</div>}
      <div style={{ overflowX: 'auto' }}>
        <table className="grammar-table">
          <thead>
            <tr>
              {headers.map((h, i) => <th key={i}>{h}</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>
                {row.map((cell, j) => (
                  <td
                    key={j}
                    className={
                      j === 0 ? '' :
                      j <= 3 && i >= 0 ? 'greek-cell' : ''
                    }
                  >
                    {cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {note && (
        <div style={{ marginTop: '0.75rem', fontFamily: 'var(--font-body)', fontSize: '0.85rem', fontStyle: 'italic', color: 'var(--text-secondary)', paddingLeft: '0.25rem' }}>
          💡 {note}
        </div>
      )}
    </div>
  )
}

function PronunciationRules({ rules }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
      {rules.map((r, i) => (
        <div key={i} className="card" style={{ display: 'flex', gap: '1rem', padding: '0.85rem 1.25rem', alignItems: 'flex-start' }}>
          <div style={{ minWidth: '200px', fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--aegean)', flexShrink: 0 }}>{r.rule}</div>
          <div style={{ flex: 1, fontFamily: 'var(--font-body)', fontSize: '0.9rem', color: 'var(--text-primary)' }}>{r.sound}</div>
          <div style={{ fontFamily: 'var(--font-display)', fontSize: '0.9rem', color: 'var(--gold)', flexShrink: 0 }}>{r.example}</div>
        </div>
      ))}
    </div>
  )
}

const TABS = ['Articles', 'Nouns', 'Verbs', 'Pronouns', 'Rules']

export default function Grammar() {
  const [tab, setTab] = useState('Articles')
  const [grammar, setGrammar] = useState(null)
  const [rules, setRules] = useState([])
  const [loading, setLoading] = useState(true)
  const [reviewSaved, setReviewSaved] = useState('')
  const playback = usePlayback()

  useEffect(() => {
    Promise.all([api.grammar(), api.pronunciationRules()])
      .then(([g, r]) => { setGrammar(g); setRules(r) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const markReviewed = async () => {
    const key = tab.toLowerCase().replaceAll(' ', '-')
    const conceptTag = tab === 'Rules' ? 'a1.pronunciation.sound-rules' : `a1.grammar.${key}`
    try {
      await api.recordCurriculumAttempt({
        greek: tab,
        english: 'Grammar reference reviewed',
        concept_tag: conceptTag,
        concept_title: `${tab} review`,
        level: 'A1',
        section_key: tab === 'Rules' ? 'pronunciation' : 'grammar',
        skill_type: tab === 'Rules' ? 'pronunciation' : 'grammar',
        user_answer: 'reviewed',
        correct_answer: 'reviewed',
        score: 82,
        ai_feedback: 'Reference reviewed; follow with active production practice.',
        mastered: false,
      })
      setReviewSaved(tab)
      setTimeout(() => setReviewSaved(''), 1800)
    } catch {}
  }

  if (loading) return (
    <div style={{ display: 'flex', justifyContent: 'center', padding: '4rem' }}>
      <div className="loading-spinner" />
    </div>
  )

  return (
    <div>
      <div className="anim-fade">
        <div className="page-title">Grammar Reference</div>
        <p className="page-subtitle">Γραμματική — The complete structure Duolingo never teaches</p>
      </div>

      <div className="tabs anim-fade anim-delay-1">
        {TABS.map(t => (
          <button key={t} className={`tab-btn${tab === t ? ' active' : ''}`} onClick={() => setTab(t)}>
            {t}
          </button>
        ))}
      </div>

      <div className="card anim-fade anim-delay-1" style={{ marginBottom: '1.25rem', display: 'flex', justifyContent: 'space-between', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
        <div>
          <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>Curriculum memory</div>
          <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
            Mark this reference pass so the CEFR dashboard can lower review pressure.
          </div>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={markReviewed}>
          {reviewSaved === tab ? 'Saved' : 'Mark reviewed'}
        </button>
      </div>

      {/* Articles */}
      {tab === 'Articles' && grammar?.articles && (
        <div className="anim-fade">
          <div style={{ fontFamily: 'var(--font-body)', fontSize: '1rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', lineHeight: 1.7, maxWidth: '700px', fontStyle: 'italic' }}>
            {grammar.articles.explanation}
          </div>

          <div className="section-title">Definite Article — "the"</div>
          <div className="grid-2" style={{ marginBottom: '1.5rem' }}>
            <ParadigmTable
              title="Singular"
              headers={grammar.articles.definite.table.headers}
              rows={grammar.articles.definite.table.rows}
            />
            <ParadigmTable
              title="Plural"
              headers={grammar.articles.definite.plural.headers}
              rows={grammar.articles.definite.plural.rows}
            />
          </div>

          <div className="section-title">Indefinite Article — "a/an"</div>
          <ParadigmTable
            headers={grammar.articles.indefinite.table.headers}
            rows={grammar.articles.indefinite.table.rows}
            note={grammar.articles.indefinite.note}
          />
        </div>
      )}

      {/* Nouns */}
      {tab === 'Nouns' && grammar?.nouns && (
        <div className="anim-fade">
          <div style={{ fontFamily: 'var(--font-body)', fontSize: '1rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', lineHeight: 1.7, maxWidth: '700px', fontStyle: 'italic' }}>
            {grammar.nouns.explanation}
          </div>
          {Object.values(grammar.nouns.genders).map(g => (
            <div key={g.title} style={{ marginBottom: '1.5rem' }}>
              <div style={{ fontFamily: 'var(--font-heading)', fontSize: '0.8rem', color: 'var(--gold)', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: '0.25rem' }}>
                {g.title}
              </div>
              <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
                Example: <span style={{ fontFamily: 'var(--font-display)', color: 'var(--text-primary)' }}>{g.example}</span>
                <ExampleAudio playback={playback} text={g.example} />
                {' '}— common ending: <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--aegean)' }}>{g.common_ending}</span>
              </div>
              <ParadigmTable
                headers={g.table.headers}
                rows={g.table.rows}
              />
            </div>
          ))}
        </div>
      )}

      {/* Verbs */}
      {tab === 'Verbs' && grammar?.verbs_present && (
        <div className="anim-fade">
          <div style={{ fontFamily: 'var(--font-body)', fontSize: '1rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', lineHeight: 1.7, maxWidth: '700px', fontStyle: 'italic' }}>
            {grammar.verbs_present.explanation}
          </div>

          {/* To Be */}
          <div className="section-title">Εἶμαι — To Be (Irregular)</div>
          <div style={{ marginBottom: '1.5rem' }}>
            <table className="grammar-table" style={{ background: 'var(--bg-elevated)', borderRadius: '8px', overflow: 'hidden' }}>
              <thead>
                <tr>{grammar.verbs_present.to_be.table.headers.map((h, i) => <th key={i}>{h}</th>)}</tr>
              </thead>
              <tbody>
                {grammar.verbs_present.to_be.table.rows.map((row, i) => (
                  <tr key={i}>
                    <td>{row[0]}</td>
                    <td className="greek-cell">{row[1]}</td>
                    <td className="ipa-cell">/{row[2]}/</td>
                    <td>{row[3]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="section-title">Group A — Regular (-ω verbs)</div>
          <div style={{ marginBottom: '1.5rem' }}>
            <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
              Example: <span style={{ fontFamily: 'var(--font-display)', color: 'var(--gold)' }}>{grammar.verbs_present.group_a.example}</span>
              <ExampleAudio playback={playback} text={grammar.verbs_present.group_a.example} />
            </div>
            <table className="grammar-table">
              <thead><tr>{grammar.verbs_present.group_a.table.headers.map((h, i) => <th key={i}>{h}</th>)}</tr></thead>
              <tbody>
                {grammar.verbs_present.group_a.table.rows.map((row, i) => (
                  <tr key={i}>
                    <td>{row[0]}</td>
                    <td className="greek-cell">{row[1]}</td>
                    <td className="ipa-cell">/{row[2]}/</td>
                    <td>{row[3]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="section-title">Group B — Stress-shifted (-ώ / -άω verbs)</div>
          <div>
            <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
              Example: <span style={{ fontFamily: 'var(--font-display)', color: 'var(--gold)' }}>{grammar.verbs_present.group_b.example}</span>
              <ExampleAudio playback={playback} text={grammar.verbs_present.group_b.example} />
            </div>
            <table className="grammar-table">
              <thead><tr>{grammar.verbs_present.group_b.table.headers.map((h, i) => <th key={i}>{h}</th>)}</tr></thead>
              <tbody>
                {grammar.verbs_present.group_b.table.rows.map((row, i) => (
                  <tr key={i}>
                    <td>{row[0]}</td>
                    <td className="greek-cell">{row[1]}</td>
                    <td className="ipa-cell">/{row[2]}/</td>
                    <td>{row[3]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Pronouns */}
      {tab === 'Pronouns' && grammar?.pronouns && (
        <div className="anim-fade">
          <div className="section-title">{grammar.pronouns.subject.title}</div>
          <div style={{ marginBottom: '0.75rem', fontFamily: 'var(--font-body)', fontSize: '0.85rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
            Greek verbs encode the person in their ending, so subject pronouns are usually omitted for emphasis only.
          </div>
          <table className="grammar-table">
            <thead><tr>{grammar.pronouns.subject.table.headers.map((h, i) => <th key={i}>{h}</th>)}</tr></thead>
            <tbody>
              {grammar.pronouns.subject.table.rows.map((row, i) => (
                <tr key={i}>
                  <td>{row[0]}</td>
                  <td className="greek-cell">{row[1]}</td>
                  <td className="ipa-cell">/{row[2]}/</td>
                  <td>{row[3]}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <div style={{ marginTop: '2rem', padding: '1.25rem', background: 'var(--aegean-glow)', border: '1px solid rgba(14,165,233,0.2)', borderRadius: '8px' }}>
            <div style={{ fontFamily: 'var(--font-heading)', fontSize: '0.8rem', color: 'var(--aegean)', marginBottom: '0.5rem', letterSpacing: '0.1em', textTransform: 'uppercase' }}>
              Key Insight
            </div>
            <div style={{ fontFamily: 'var(--font-body)', fontSize: '0.95rem', color: 'var(--text-primary)', lineHeight: 1.7 }}>
              In Greek, the verb ending tells you the person and number. <span style={{ fontFamily: 'var(--font-display)', color: 'var(--gold)' }}>γράφω</span> already means "I write" — adding <span style={{ fontFamily: 'var(--font-display)', color: 'var(--gold)' }}>εγώ</span> is optional emphasis. This is why native speakers rarely say the pronoun.
            </div>
          </div>
        </div>
      )}

      {/* Pronunciation Rules */}
      {tab === 'Rules' && (
        <div className="anim-fade">
          <div style={{ fontFamily: 'var(--font-body)', fontSize: '1rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', lineHeight: 1.7, maxWidth: '700px', fontStyle: 'italic' }}>
            Modern Greek has consistent pronunciation rules. Once you learn these patterns, you can read any Greek word correctly.
          </div>
          <PronunciationRules rules={rules} />
        </div>
      )}
    </div>
  )
}
