import { lazy, Suspense, useEffect, useState } from 'react'
import api from '../api'
import FuturisticCard from '../components/futuristic/FuturisticCard'
import ProgressRing from '../components/futuristic/ProgressRing'

const AnalyticsCharts = lazy(() => import('../components/analytics/AnalyticsCharts'))

function ChartsSkeleton() {
  return (
    <div className="grid-2" style={{ marginBottom: '1.5rem' }} aria-label="Loading charts">
      <div className="skeleton chart-skeleton" />
      <div className="skeleton chart-skeleton" />
    </div>
  )
}

function MistakesCard({ stats }) {
  const errorData = (stats?.top_phoneme_errors || []).map(e => ({ pattern: e.pattern, count: e.count }))
  if (errorData.length === 0) return null

  return (
    <FuturisticCard tone="warn" animated={false} style={{ marginTop: '1.5rem' }}>
      <div className="section-title">Mistakes to repair</div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        {errorData.map((e, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--error)', minWidth: '80px' }}>{e.pattern}</div>
            <div className="progress-bar-wrap" style={{ flex: 1 }}>
              <div className="progress-bar-fill" style={{
                width: `${(e.count / errorData[0].count) * 100}%`,
                background: 'linear-gradient(90deg, var(--error), rgba(239,68,68,0.55))',
              }} />
            </div>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: 'var(--text-muted)', minWidth: '24px', textAlign: 'right' }}>{e.count}x</div>
          </div>
        ))}
      </div>
    </FuturisticCard>
  )
}

function WeakestWordsCard({ stats }) {
  if (!stats?.weakest_words?.length) return null

  return (
    <FuturisticCard animated={false} style={{ marginTop: '1.5rem' }}>
      <div className="section-title">Words needing work</div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
        {stats.weakest_words.map((w, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '1rem', padding: '0.55rem 0.8rem', borderRadius: 'var(--radius-sm)', background: 'var(--bg-overlay)' }}>
            <span style={{ fontFamily: 'var(--font-display)', fontSize: '1.1rem', color: 'var(--text-primary)', minWidth: '100px' }}>{w.word}</span>
            <div className="progress-bar-wrap" style={{ flex: 1 }}>
              <div className="progress-bar-fill" style={{
                width: `${w.avg_score}%`,
                background: w.avg_score < 50 ? 'linear-gradient(90deg, var(--error), rgba(239,68,68,0.55))' : 'linear-gradient(90deg, var(--warning), rgba(245,158,11,0.55))',
              }} />
            </div>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: w.avg_score < 50 ? 'var(--error)' : 'var(--warning)', minWidth: '36px' }}>{Math.round(w.avg_score)}%</span>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.65rem', color: 'var(--text-muted)' }}>{w.attempts}x</span>
          </div>
        ))}
      </div>
    </FuturisticCard>
  )
}

export default function Analytics() {
  const [stats, setStats] = useState(null)
  const [curriculum, setCurriculum] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.progress(),
      api.curriculumProgress().catch(() => null),
    ])
      .then(([nextStats, nextCurriculum]) => {
        setStats(nextStats)
        setCurriculum(nextCurriculum)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div style={{ display: 'flex', justifyContent: 'center', padding: '4rem' }}>
      <div className="loading-spinner" />
    </div>
  )

  const hasPracticeData = stats && stats.total_sessions > 0
  const sections = curriculum?.section_cards || []
  const readiness = Math.round(Number(curriculum?.graduation?.overall_readiness ?? curriculum?.overall_progress) || 0)
  const nextLevel = curriculum?.next_level || 'A2'

  return (
    <div>
      <div className="dash-head" style={{ marginBottom: '1.5rem' }}>
        <div>
          <div className="fcard-eyebrow" style={{ marginBottom: 2 }}>Progress</div>
          <h1 className="dash-hello">Your mastery, measured</h1>
          <div className="dash-sub">Skill mastery, readiness, and the mistakes worth repairing next.</div>
        </div>
        {curriculum && (
          <span className="level-chip"><span aria-hidden="true">◆</span> Level {curriculum.level || 'A1'}</span>
        )}
      </div>

      {sections.length > 0 && (
        <>
          <h2 className="section-title">Skill mastery</h2>
          <div className="grid-auto" style={{ marginBottom: '1.5rem' }}>
            {sections.map((s, i) => {
              const pct = Math.round(Number(s.progress) || 0)
              return (
                <FuturisticCard key={s.key} animated={false}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <ProgressRing value={pct} size={72} gradient={i % 2 ? 'aegean' : 'lav'} animated={false} />
                    <div style={{ minWidth: 0 }}>
                      <div className="level-stat-name">{s.title}</div>
                      <div className="level-stat-note">
                        {s.mastered_count || 0} mastered · {s.review_due_count || 0} due
                      </div>
                    </div>
                  </div>
                </FuturisticCard>
              )
            })}
          </div>
        </>
      )}

      {curriculum && (
        <FuturisticCard tone="lav" animated={false} className="anim-fade" style={{ marginBottom: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1.4rem', flexWrap: 'wrap' }}>
            <ProgressRing value={readiness} size={108} gradient="lav" sublabel="ready" animated={false} />
            <div style={{ minWidth: 0, flex: 1 }}>
              <div className="fcard-eyebrow">Graduation readiness</div>
              <div className="fcard-title" style={{ fontSize: '1.3rem' }}>
                {curriculum.graduation?.eligible_to_graduate
                  ? `Eligible to graduate to ${nextLevel}`
                  : `${readiness}% toward ${nextLevel}`}
              </div>
              <div className="level-stat-note" style={{ marginTop: '0.3rem' }}>
                {curriculum.weak_concepts?.length || 0} weak concepts · {curriculum.review_due?.length || 0} reviews due
              </div>
              <div className="progress-bar-wrap" style={{ marginTop: '0.8rem' }}>
                <div className="progress-bar-fill" style={{ width: `${Math.min(100, readiness)}%` }} />
              </div>
            </div>
          </div>
        </FuturisticCard>
      )}

      {!hasPracticeData ? (
        <FuturisticCard animated={false} style={{ textAlign: 'center', padding: '3.5rem 2rem' }}>
          <div style={{ fontSize: '2.6rem', opacity: 0.25, marginBottom: '0.8rem' }}>◎</div>
          <div className="fcard-title" style={{ marginBottom: '0.3rem' }}>No pronunciation data yet</div>
          <div className="level-stat-note">Practice a few words in the Pronunciation Lab to unlock your trend charts.</div>
        </FuturisticCard>
      ) : (
        <>
          <div className="grid-3" style={{ marginBottom: '1.5rem' }}>
            <FuturisticCard tone="lav" animated={false}>
              <div className="stat-label">Practice sessions</div>
              <div className="stat-value">{stats.total_sessions}</div>
            </FuturisticCard>
            <FuturisticCard animated={false}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <ProgressRing value={stats.avg_score} size={72} gradient="aegean" animated={false} />
                <div>
                  <div className="stat-label">Overall avg score</div>
                  <div className="level-stat-note">across all attempts</div>
                </div>
              </div>
            </FuturisticCard>
            <FuturisticCard tone="success" animated={false}>
              <div className="stat-label">Days active (last 30)</div>
              <div className="stat-value" style={{ color: 'var(--success)' }}>{stats.streak_days}</div>
            </FuturisticCard>
          </div>

          <Suspense fallback={<ChartsSkeleton />}>
            <AnalyticsCharts stats={stats} />
          </Suspense>

          <MistakesCard stats={stats} />
          <WeakestWordsCard stats={stats} />
        </>
      )}
    </div>
  )
}
