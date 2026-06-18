import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import api from '../../api'
import { useApp } from '../../store'
import Avatar from '../Avatar'
import { playGreekReference } from '../../utils/speech'
import CurriculumSectionCard from './CurriculumSectionCard'
import ConceptProgressBadge from './ConceptProgressBadge'
import DashboardHero from '../futuristic/DashboardHero'
import RetentionRail from '../futuristic/RetentionRail'
import QuickSession from '../futuristic/QuickSession'
import RewardToast from '../futuristic/RewardToast'
import dashboardCache, {
  hasOverview,
  setOverview,
  setGreeting as cacheGreeting,
  getSection as cacheGetSection,
  setSection as cacheSetSection,
} from '../../utils/dashboardCache'

const TABS = [
  { key: 'overview', label: 'Overview' },
  { key: 'milestones', label: 'Milestones' },
  { key: 'lessons', label: 'Lessons' },
  { key: 'grammar', label: 'Grammar' },
  { key: 'vocabulary', label: 'Vocabulary' },
  { key: 'pronunciation', label: 'Pronunciation' },
  { key: 'speaking', label: 'Speaking' },
  { key: 'listening', label: 'Listening' },
  { key: 'reading', label: 'Reading' },
  { key: 'writing', label: 'Writing' },
  { key: 'exam', label: 'Exam Readiness' },
]

function timeGreeting() {
  const h = new Date().getHours()
  if (h < 12) return 'Good morning'
  if (h < 18) return 'Good afternoon'
  return 'Good evening'
}

function splitHomeSnapshot(snapshot = {}) {
  const progress = {
    level: snapshot.level,
    next_level: snapshot.next_level,
    overall_progress: snapshot.overall_progress,
    section_cards: snapshot.section_cards || [],
    weak_concepts: snapshot.weak_concepts || [],
    review_due: snapshot.review_due || [],
    graduation: snapshot.graduation || null,
    recent_wins: snapshot.recent_wins || [],
    recent_mistakes: snapshot.recent_mistakes || [],
    status: snapshot.status || 'ok',
  }
  const recommendations = {
    level: snapshot.level,
    recommended_practice: snapshot.recommended_practice || null,
    weak_concepts: snapshot.weak_concepts || [],
    review_due: snapshot.review_due || [],
    daily_plan: snapshot.daily_plan || null,
    status: snapshot.status || 'ok',
    source: snapshot.source || 'snapshot',
  }
  const overviewSection = {
    key: 'overview',
    title: 'Overview',
    items: snapshot.section_cards || [],
    provider: snapshot.source || 'snapshot',
  }
  return {
    progress,
    recommendations,
    dailyPlan: snapshot.daily_plan || null,
    greeting: snapshot.greeting || null,
    overviewSection,
    retention: snapshot.retention || null,
    quickPick: snapshot.quick_pick || null,
  }
}

// Earned celebrations fire on real events only and once per day. We dedupe by
// the event's date via sessionStorage so a milestone isn't re-celebrated on
// every remount/background refresh.
function streakRewardFor(retention) {
  const ev = retention?.today_event
  if (!ev || !ev.date || !ev.changed) return null
  const key = `gphone-streak-${ev.date}`
  if (typeof sessionStorage !== 'undefined' && sessionStorage.getItem(key)) return null
  let reward = null
  if (ev.new_milestone) {
    reward = { icon: '◆', title: `${ev.new_milestone}-day streak`, sub: 'Consistency is the real shortcut.' }
  } else if (ev.freeze_earned) {
    reward = { icon: '❄', title: 'Streak freeze earned', sub: 'It auto-covers a missed day.' }
  } else if (ev.freeze_used) {
    reward = { icon: '❄', title: 'Streak saved', sub: 'A freeze covered your day off.' }
  }
  if (reward && typeof sessionStorage !== 'undefined') sessionStorage.setItem(key, '1')
  return reward
}

function CompactHomeQuestion({ greeting, loading, onReload }) {
  const [answer, setAnswer] = useState('')
  const [saved, setSaved] = useState(false)
  const [avatarState, setAvatarState] = useState('idle')

  const hearQuestion = async () => {
    if (!greeting?.question) return
    setAvatarState('speaking')
    try {
      await playGreekReference(greeting.question)
    } catch {
      /* optional audio */
    } finally {
      setAvatarState('idle')
    }
  }

  const submitAnswer = async () => {
    if (!greeting?.id || !answer.trim()) return
    try {
      await api.answerHome(greeting.id, answer.trim())
      setSaved(true)
      setAnswer('')
      onReload?.()
      setTimeout(() => setSaved(false), 1800)
    } catch {
      setSaved(false)
    }
  }

  return (
    <section className="home-mini-card card" data-testid="home-mini-card">
      <Avatar state={avatarState} size={82} />
      <div className="home-mini-copy">
        <div className="eyebrow">{timeGreeting()}</div>
        {loading ? (
          <div className="skeleton" style={{ height: 22, width: '70%' }} />
        ) : greeting ? (
          <>
            <div className="home-mini-question">
              {greeting.question}
              <button className="bubble-play" onClick={hearQuestion} title="Hear question">
                Hear
              </button>
            </div>
            {greeting.question_en && <p>{greeting.question_en}</p>}
            <div className="home-mini-answer">
              <input
                className="input-field"
                value={answer}
                onChange={(event) => setAnswer(event.target.value)}
                onKeyDown={(event) => event.key === 'Enter' && submitAnswer()}
                placeholder="Answer in Greek or English"
              />
              <button className="btn btn-secondary btn-sm" disabled={!answer.trim()} onClick={submitAnswer}>
                {saved ? 'Saved' : 'Reply'}
              </button>
            </div>
          </>
        ) : (
          <p>Start the backend to get a fresh question from Eleni.</p>
        )}
      </div>
    </section>
  )
}

function SectionDetail({ section, loading, error }) {
  if (loading) {
    return <div className="card curriculum-section-detail">Loading section...</div>
  }
  if (error) {
    return <div className="alert alert-warn">Section unavailable: {error}</div>
  }
  if (!section?.items?.length) {
    return <div className="card curriculum-section-detail">No concepts found for this section.</div>
  }

  return (
    <section className="curriculum-section-detail" data-testid="section-detail">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">Current level section</div>
          <h2>{section.title}</h2>
        </div>
        <span className="provider-line compact">provider: {section.provider || 'fallback'}</span>
      </div>

      <div className="section-concepts-grid">
        {section.items.map((concept) => (
          <article className="concept-detail-card card" key={concept.concept_tag || concept.key || concept.title}>
            <div className="curriculum-card-title-row">
              <h3>{concept.title}</h3>
              <ConceptProgressBadge status={concept.status} progress={concept.progress} />
            </div>
            <p>{concept.description}</p>

            <div className="progress-bar-wrap">
              <div className="progress-bar-fill" style={{ width: `${Math.min(100, concept.progress || 0)}%` }} />
            </div>

            {concept.examples?.length > 0 && (
              <div className="examples-list">
                {concept.examples.slice(0, 3).map((example, index) => (
                  <div key={`${concept.concept_tag}:${index}`}>
                    <strong>{example.greek || concept.title}</strong>
                    <span>{example.english}</span>
                  </div>
                ))}
              </div>
            )}

            {concept.recent_attempts?.length > 0 && (
              <div className="attempt-history">
                {concept.recent_attempts.map((attempt, index) => (
                  <span key={`${concept.concept_tag}:attempt:${index}`}>
                    {attempt.skill_type}: {Math.round(attempt.score || 0)}%
                  </span>
                ))}
              </div>
            )}

            <div className="next-exercise">
              <span>{concept.next_recommended_exercise?.label || 'Practice next example'}</span>
            </div>

            <div className="curriculum-card-actions">
              <Link className="btn btn-primary btn-sm" to={concept.route || '/tutor'}>
                Practice
              </Link>
              <Link className="btn btn-ghost btn-sm" to="/analytics">
                Review
              </Link>
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}

function LevelCheckPanel({ check, scores, setScores, result, submitting, onSubmit, onClose }) {
  if (!check) return null

  return (
    <section className="level-check-panel card" data-testid="level-check-panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">{check.level} to {check.next_level}</div>
          <h2>Level check</h2>
        </div>
        <button className="btn btn-ghost btn-sm" onClick={onClose}>Close</button>
      </div>

      <div className="level-check-grid">
        {check.tasks.map((task) => (
          <label key={task.id} className="level-check-task">
            <span>{task.skill_type}</span>
            <strong>{task.prompt}</strong>
            <small>{task.greek} - {task.english}</small>
            <input
              type="number"
              min="0"
              max="100"
              value={scores[task.id] ?? 80}
              onChange={(event) => setScores((current) => ({ ...current, [task.id]: event.target.value }))}
            />
          </label>
        ))}
      </div>

      {result && (
        <div className="level-check-result" data-testid="level-check-result">
          <strong>{Math.round(result.score || 0)}% overall</strong>
          <span>{result.eligible_to_graduate ? 'Eligible to graduate' : 'Keep repairing the listed gaps'}</span>
        </div>
      )}

      <button className="btn btn-primary" onClick={onSubmit} disabled={submitting}>
        {submitting ? 'Submitting...' : 'Submit level check'}
      </button>
    </section>
  )
}

export default function CurriculumDashboard() {
  const { state } = useApp()
  const [progress, setProgress] = useState(dashboardCache.progress)
  const [recommendations, setRecommendations] = useState(dashboardCache.recommendations)
  const [dailyPlan, setDailyPlan] = useState(dashboardCache.dailyPlan)
  const [greeting, setGreeting] = useState(dashboardCache.greeting)
  const [homeLoading, setHomeLoading] = useState(!dashboardCache.greetingLoaded)
  // Only block the whole view with a spinner on the very first load of the
  // session. After that, remounts render instantly from cache and refresh
  // silently in the background.
  const [loading, setLoading] = useState(!hasOverview())
  const [error, setError] = useState('')
  const [activeTab, setActiveTab] = useState('overview')
  const [section, setSection] = useState(cacheGetSection('overview'))
  const [sectionLoading, setSectionLoading] = useState(false)
  const [sectionError, setSectionError] = useState('')
  const [remediation, setRemediation] = useState(null)
  const [remediationLoadingTag, setRemediationLoadingTag] = useState('')
  const [startingLesson, setStartingLesson] = useState(false)
  const [startedLesson, setStartedLesson] = useState(null)
  const [levelCheck, setLevelCheck] = useState(null)
  const [levelCheckScores, setLevelCheckScores] = useState({})
  const [levelCheckResult, setLevelCheckResult] = useState(null)
  const [levelCheckBusy, setLevelCheckBusy] = useState(false)
  const [retention, setRetention] = useState(null)
  const [quickPick, setQuickPick] = useState(null)
  const [quickOpen, setQuickOpen] = useState(false)
  const [quickBusy, setQuickBusy] = useState(false)
  const [quickCompleting, setQuickCompleting] = useState(false)
  const [reward, setReward] = useState(null)
  const [progStatus, setProgStatus] = useState(null)

  const loadGreeting = () => {
    // Only show the skeleton when we have nothing cached yet.
    if (!dashboardCache.greetingLoaded) setHomeLoading(true)
    api.homeGreeting()
      .then((next) => {
        cacheGreeting(next)
        setGreeting(next)
      })
      .catch(() => {
        if (!dashboardCache.greetingLoaded) setGreeting(null)
      })
      .finally(() => setHomeLoading(false))
  }

  useEffect(() => {
    let active = true
    const hadCache = hasOverview()
    // Spinner only on the first ever load; cached remounts refresh silently.
    if (!hadCache) setLoading(true)
    setError('')
    api.home()
      .then((snapshot) => {
        const {
          progress: nextProgress,
          recommendations: nextRecommendations,
          dailyPlan: nextDailyPlan,
          greeting: nextGreeting,
          overviewSection,
          retention: nextRetention,
          quickPick: nextQuickPick,
        } = splitHomeSnapshot(snapshot)
        setOverview({
          progress: nextProgress,
          recommendations: nextRecommendations,
          dailyPlan: nextDailyPlan,
        })
        cacheSetSection('overview', overviewSection)
        cacheGreeting(nextGreeting)
        if (!active) return
        setProgress(nextProgress)
        setRecommendations(nextRecommendations)
        setDailyPlan(nextDailyPlan)
        setSection(overviewSection)
        setGreeting(nextGreeting)
        setRetention(nextRetention)
        setQuickPick(nextQuickPick)
        const earned = streakRewardFor(nextRetention)
        if (earned) setReward(earned)
        setHomeLoading(false)
      })
      .catch((err) => {
        // Never clobber a working cached view if a background refresh fails.
        if (active && !hadCache) setError(err.message || 'Curriculum progress unavailable')
      })
      .finally(() => {
        if (active) {
          setLoading(false)
          setHomeLoading(false)
        }
      })
    return () => {
      active = false
    }
  }, [])

  // Mastery frontier + the controller's next decision — the only place the app
  // shows the *production-ready* proportion (recognise vs. actually produce).
  useEffect(() => {
    let active = true
    api.progressionStatus()
      .then((next) => { if (active) setProgStatus(next) })
      .catch(() => {})
    return () => { active = false }
  }, [])

  useEffect(() => {
    let active = true
    if (activeTab === 'overview') {
      setSection(cacheGetSection('overview'))
      setSectionLoading(false)
      setSectionError('')
      return () => {
        active = false
      }
    }
    const cached = cacheGetSection(activeTab)
    if (cached) {
      // Show cached section instantly, refresh quietly underneath.
      setSection(cached)
      setSectionLoading(false)
    } else {
      setSection(null)
      setSectionLoading(true)
    }
    setSectionError('')
    api.curriculumSection(activeTab)
      .then((nextSection) => {
        cacheSetSection(activeTab, nextSection)
        if (active) setSection(nextSection)
      })
      .catch((err) => {
        if (active && !cached) setSectionError(err.message || 'Section unavailable')
      })
      .finally(() => {
        if (active) setSectionLoading(false)
      })
    return () => {
      active = false
    }
  }, [activeTab])

  const handleRemediate = async (concept) => {
    setRemediationLoadingTag(concept.concept_tag)
    try {
      const next = await api.getRemediation({
        concept_tag: concept.concept_tag,
        section_key: concept.section_key,
        recent_mistake: concept.recent_mistake,
      })
      setRemediation(next)
    } finally {
      setRemediationLoadingTag('')
    }
  }

  const handleStartLesson = async (rec) => {
    setStartingLesson(true)
    try {
      const started = await api.startRecommendedLesson({
        concept_tag: rec.concept_tag,
        section_key: rec.section_key,
      })
      setStartedLesson(started)
    } finally {
      setStartingLesson(false)
    }
  }

  const handleStartLevelCheck = async () => {
    setLevelCheckBusy(true)
    try {
      const check = await api.startLevelCheck()
      setLevelCheck(check)
      setLevelCheckResult(null)
      setLevelCheckScores(
        Object.fromEntries((check.tasks || []).map((task) => [task.id, 80])),
      )
    } finally {
      setLevelCheckBusy(false)
    }
  }

  const handleSubmitLevelCheck = async () => {
    if (!levelCheck) return
    setLevelCheckBusy(true)
    try {
      const responses = levelCheck.tasks.map((task) => ({
        task_id: task.id,
        concept_tag: task.concept_tag,
        skill_type: task.skill_type,
        score: Number(levelCheckScores[task.id] ?? 0),
      }))
      setLevelCheckResult(await api.submitLevelCheck({ check_id: levelCheck.id, responses }))
    } finally {
      setLevelCheckBusy(false)
    }
  }

  const handleQuickStart = () => setQuickOpen(true)

  const handleQuickComplete = async (score, wordResults) => {
    setQuickCompleting(true)
    try {
      const res = await api.quickComplete({
        concept_tag: quickPick?.concept_tag,
        section_key: quickPick?.section_key,
        score,
        word_results: wordResults || [],
      })
      if (res?.retention) {
        setRetention(res.retention)
        const earned = streakRewardFor(res.retention)
        setReward(earned || { icon: '✓', title: 'Quick win saved', sub: `Streak: ${res.retention.streak} day${res.retention.streak === 1 ? '' : 's'}` })
      }
      setQuickOpen(false)
    } finally {
      setQuickCompleting(false)
    }
  }

  const handleSetGoal = async (goal) => {
    setRetention((r) => (r ? { ...r, daily_goal: goal } : r)) // optimistic
    try {
      await api.setDailyGoal(goal)
    } catch {
      /* snapshot stays authoritative on next load */
    }
  }

  const llm = state.backendStatus?.llm
  const llmUnavailable = llm && llm.available === false
  const llmWarning = llm?.provider === 'deepseek'
    ? 'DeepSeek is selected, but DEEPSEEK_API_KEY is not configured. Add it to backend/.env or the project .env to enable generated coaching.'
    : 'LM Studio is unavailable. Simple fallback content remains enabled.'

  if (loading) {
    return (
      <div className="curriculum-dashboard">
        <div className="card curriculum-loading">Loading CEFR dashboard...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="curriculum-dashboard">
        <div className="alert alert-warn">Curriculum dashboard unavailable: {error}</div>
      </div>
    )
  }

  const recommended = recommendations?.recommended_practice

  return (
    <div className="curriculum-dashboard" data-testid="curriculum-dashboard">
      <DashboardHero
        progress={progress}
        recommendation={recommended}
        onStudyNext={handleStartLesson}
        starting={startingLesson}
        started={startedLesson}
        onStartLevelCheck={handleStartLevelCheck}
        levelCheckBusy={levelCheckBusy}
      />

      <RetentionRail
        retention={retention}
        quickPick={quickPick}
        onQuickStart={handleQuickStart}
        onSetGoal={handleSetGoal}
        quickBusy={quickBusy}
      />

      {progStatus?.frontier?.items > 0 && (
        <section
          className="card"
          data-testid="mastery-frontier"
          style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '1rem', justifyContent: 'space-between' }}
        >
          <div>
            <div className="eyebrow">Mastery frontier</div>
            <strong style={{ fontSize: '1.4rem' }}>{Math.round((progStatus.frontier.frontier || 0) * 100)}%</strong>
            <span style={{ marginLeft: '0.5rem', color: 'var(--text-muted)', fontSize: '0.8rem' }}>
              {progStatus.frontier.production_ready}/{progStatus.frontier.items} concepts production-ready
            </span>
          </div>
          {progStatus.next_action?.reason?.primary && (
            <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', fontStyle: 'italic', maxWidth: '52%' }}>
              Next: {progStatus.next_action.reason.primary}
            </div>
          )}
        </section>
      )}

      {llmUnavailable && (
        <div className="alert alert-warn curriculum-alert">
          <span>{llmWarning}</span>
        </div>
      )}

      <LevelCheckPanel
        check={levelCheck}
        scores={levelCheckScores}
        setScores={setLevelCheckScores}
        result={levelCheckResult}
        submitting={levelCheckBusy}
        onSubmit={handleSubmitLevelCheck}
        onClose={() => setLevelCheck(null)}
      />

      <nav className="curriculum-tabs" aria-label="Curriculum sections">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            className={`curriculum-tab ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      {activeTab === 'overview' ? (
        <div className="curriculum-overview-grid">
          {(progress?.section_cards || []).map((sectionCard) => (
            <CurriculumSectionCard
              key={sectionCard.key}
              section={sectionCard}
              onOpen={(key) => setActiveTab(key)}
            />
          ))}
        </div>
      ) : (
        <SectionDetail section={section} loading={sectionLoading} error={sectionError} />
      )}

      <AnimatePresence>
        {quickOpen && (
          <motion.div className="lesson-overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.1 }}>
            <motion.div
              className="lesson-overlay-panel card"
              initial={{ y: 14, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              exit={{ y: 10, opacity: 0 }}
              transition={{ duration: 0.14, ease: [0.22, 1, 0.36, 1] }}
            >
              <div className="lesson-overlay-head">
                <div>
                  <div className="fcard-eyebrow">Quick win · 2 minutes</div>
                  <h2 style={{ margin: '2px 0 0' }}>{quickPick?.title || 'Quick session'}</h2>
                </div>
                <button className="btn btn-ghost btn-sm" onClick={() => setQuickOpen(false)}>✕ Close</button>
              </div>
              <QuickSession
                loadExercises={() => api.quickStart({ concept_tag: quickPick?.concept_tag, section_key: quickPick?.section_key })}
                onComplete={handleQuickComplete}
                completing={quickCompleting}
                onClose={() => setQuickOpen(false)}
              />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <RewardToast reward={reward} onDone={() => setReward(null)} />
    </div>
  )
}
