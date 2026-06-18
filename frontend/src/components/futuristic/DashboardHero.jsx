import { useState } from 'react'
import { Link } from 'react-router-dom'
import FuturisticCard from './FuturisticCard'
import ProgressRing from './ProgressRing'
import MilestoneBracket from './MilestoneBracket'
import StudyNextCard from './StudyNextCard'
import { playGreekReference } from '../../utils/speech'

const LEVELS = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']

const PHRASES = [
  { greek: 'Σιγά σιγά, όλα γίνονται.', en: 'Slowly slowly, everything gets done.' },
  { greek: 'Να πάρω έναν καφέ;', en: 'Can I get a coffee?' },
  { greek: 'Πάμε για μια βόλτα;', en: 'Shall we go for a walk?' },
  { greek: 'Δεν πειράζει, όλα καλά.', en: "It doesn't matter, all good." },
  { greek: 'Σήμερα μαθαίνω κάτι καινούριο.', en: 'Today I learn something new.' },
]

function timeGreeting() {
  const h = new Date().getHours()
  if (h < 12) return 'Good morning'
  if (h < 18) return 'Good afternoon'
  return 'Good evening'
}

function levelStateAt(i, currentIdx) {
  if (i < currentIdx) return 'done'
  if (i === currentIdx) return 'current'
  return 'todo'
}

export default function DashboardHero({
  progress,
  recommendation,
  onStudyNext,
  starting,
  started,
  onStartLevelCheck,
  levelCheckBusy,
}) {
  const level = progress?.level || 'A1'
  const nextLevel = progress?.next_level || 'A2'
  const overall = Math.round(Number(progress?.overall_progress) || 0)
  const graduation = progress?.graduation || {}
  const readiness = Math.round(Number(graduation.overall_readiness ?? overall) || 0)
  const weak = progress?.weak_concepts || []
  const reviewDue = progress?.review_due || []
  const sections = progress?.section_cards || []
  const currentIdx = Math.max(0, LEVELS.indexOf(level))

  const stages = LEVELS.map((id, i) => ({ id, name: id, state: levelStateAt(i, currentIdx) }))

  const rec = recommendation || {}
  const studyTitle = rec.title || 'Continue your current-level practice'
  const studyReason = rec.reason || 'Chosen from your weak, review-due, and not-yet-started concepts.'

  const strongest = [...sections].sort((a, b) => (b.progress || 0) - (a.progress || 0))[0]
  const recentWin = graduation.eligible_to_graduate
    ? { label: `Ready for the ${nextLevel} level check`, icon: '✦' }
    : strongest
      ? { label: `Strongest: ${strongest.title} · ${Math.round(strongest.progress || 0)}%`, icon: '✦' }
      : { label: 'Every attempt builds your level', icon: '✦' }

  const phrase = PHRASES[new Date().getDate() % PHRASES.length]
  const [hearing, setHearing] = useState(false)
  const hearPhrase = async () => {
    setHearing(true)
    try { await playGreekReference(phrase.greek) } catch { /* optional */ } finally { setHearing(false) }
  }

  return (
    <div className="dash" data-testid="dashboard-hero">
      {/* ── Header ── */}
      <div className="dash-head">
        <div>
          <div className="fcard-eyebrow" style={{ marginBottom: 3 }}>{timeGreeting()}</div>
          <h1 className="dash-hello">Your Greek, στα ίσια.</h1>
          <div className="dash-sub">One clear next step — everything else is taken care of.</div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.7rem' }}>
          <span className="level-chip"><span aria-hidden="true">◆</span> Level {level}</span>
          <button className="btn btn-secondary" onClick={onStartLevelCheck} disabled={levelCheckBusy}>
            {levelCheckBusy ? 'Starting…' : 'Level check'}
          </button>
        </div>
      </div>

      {/* ── 2-col hero grid ── */}
      <div className="dash-hero-grid">
        {/* Main column: Study CTA + milestone bracket */}
        <div className="dash-col">
          <StudyNextCard
            title={studyTitle}
            reason={studyReason}
            shape={rec.lesson_shape}
            shapeReason={rec.shape_reason}
            cta={starting ? 'Creating…' : 'Start now'}
            onClick={() => onStudyNext?.(rec)}
            disabled={starting}
          />
          {started && (
            <div className="inline-success" data-testid="recommended-started">Lesson queued in Tutor.</div>
          )}
          <FuturisticCard pad="sm" delay={0.03}>
            <div className="fcard-eyebrow">CEFR journey · next stop {nextLevel}</div>
            <div style={{ marginTop: '0.55rem' }}>
              <MilestoneBracket stages={stages} />
            </div>
          </FuturisticCard>
        </div>

        {/* Sidebar: progress + today's stats */}
        <div className="dash-col">
          <FuturisticCard tone="lav" delay={0.02}>
            <div className="fcard-eyebrow">Level standing</div>
            <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center', marginTop: '0.7rem' }}>
              <ProgressRing value={overall} size={88} gradient="lav" />
              <div>
                <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.55rem', fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1.05 }}>
                  {overall}%
                </div>
                <div className="level-stat-name">{level} progress</div>
                <div className="level-stat-note">{readiness}% graduation readiness</div>
              </div>
            </div>
          </FuturisticCard>

          <FuturisticCard delay={0.04}>
            <div className="fcard-eyebrow" style={{ marginBottom: '0.5rem' }}>Today</div>
            <div className="widget-row">
              <span className="widget-ic aegean" aria-hidden="true">↺</span>
              <div className="widget-main">
                <div className="widget-label">Review due</div>
                <div className="widget-value">
                  {reviewDue.length} item{reviewDue.length === 1 ? '' : 's'}
                  {reviewDue[0] ? ` · ${reviewDue[0].title}` : ''}
                </div>
              </div>
            </div>
            <div className="widget-row">
              <span className="widget-ic" aria-hidden="true">➜</span>
              <div className="widget-main">
                <div className="widget-label">Next focus</div>
                <div className="widget-value">{rec.title || 'Current-level practice'}</div>
              </div>
            </div>
            <div className="widget-row">
              <span className="widget-ic success" aria-hidden="true">{recentWin.icon}</span>
              <div className="widget-main">
                <div className="widget-label">Recent win</div>
                <div className="widget-value">{recentWin.label}</div>
              </div>
            </div>

            {weak.length > 0 && (
              <div style={{ marginTop: '0.65rem', paddingTop: '0.65rem', borderTop: '1px solid var(--border-subtle)' }}>
                <div className="fcard-eyebrow" style={{ marginBottom: '0.35rem' }}>Weak spots</div>
                <div className="chip-wrap">
                  {weak.slice(0, 4).map((c) => (
                    <span className="chip warn" key={c.concept_tag}>{c.title}</span>
                  ))}
                </div>
              </div>
            )}

            <Link className="btn btn-ghost btn-sm" to="/analytics" style={{ marginTop: '0.85rem', display: 'inline-flex' }}>
              Full analytics
            </Link>
          </FuturisticCard>

          {/* Phrase of the day — compact */}
          <FuturisticCard pad="sm" tone="aegean" delay={0.06}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem' }}>
              <div className="fcard-eyebrow" style={{ margin: 0 }}>Phrase of the day</div>
              <button className="btn btn-secondary btn-sm" onClick={hearPhrase} disabled={hearing} style={{ flexShrink: 0 }}>
                {hearing ? '…' : '▶'}
              </button>
            </div>
            <div className="phrase-greek" style={{ marginTop: '0.4rem', fontSize: '1.15rem' }}>{phrase.greek}</div>
            <div className="phrase-en" style={{ fontSize: '0.85rem' }}>{phrase.en}</div>
          </FuturisticCard>
        </div>
      </div>
    </div>
  )
}
