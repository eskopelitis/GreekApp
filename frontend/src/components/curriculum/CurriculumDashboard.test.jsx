import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { AppProvider } from '../../store'
import CurriculumDashboard from './CurriculumDashboard'
import { resetDashboardCache } from '../../utils/dashboardCache'

const apiMock = vi.hoisted(() => ({
  health: vi.fn(),
  vocabulary: vi.fn(),
  alphabet: vi.fn(),
  progress: vi.fn(),
  settings: vi.fn(),
  home: vi.fn(),
  curriculumProgress: vi.fn(),
  curriculumRecommendations: vi.fn(),
  curriculumSection: vi.fn(),
  dailyPlan: vi.fn(),
  refreshDailyPlan: vi.fn(),
  startRecommendedLesson: vi.fn(),
  getRemediation: vi.fn(),
  startLevelCheck: vi.fn(),
  submitLevelCheck: vi.fn(),
  homeGreeting: vi.fn(),
  answerHome: vi.fn(),
  quickStart: vi.fn(),
  quickComplete: vi.fn(),
  setDailyGoal: vi.fn(),
}))

vi.mock('../../api', () => ({ default: apiMock, api: apiMock }))
vi.mock('../../utils/speech', () => ({ playGreekReference: vi.fn(() => Promise.resolve()) }))
vi.mock('../Avatar', () => ({ default: () => <div data-testid="avatar" /> }))

const sectionCard = {
  key: 'grammar',
  title: 'Grammar Essentials',
  route: '/grammar',
  progress: 42,
  mastered_count: 1,
  learning_count: 2,
  weak_count: 1,
  review_due_count: 1,
  total_count: 4,
  status: 'learning',
  recommended_next_lesson: {
    label: 'Practice articles',
    concept_tag: 'a1.grammar.articles',
    route: '/grammar',
  },
}

const weakConcept = {
  concept_tag: 'a1.vocabulary.greetings',
  section_key: 'vocabulary',
  title: 'Greetings',
  description: 'Recognize and recall greetings.',
  status: 'weak',
  progress: 35,
  recent_mistake: 'Missed hello.',
  route: '/vocabulary',
}

const progress = {
  level: 'A1',
  next_level: 'A2',
  overall_progress: 44,
  section_cards: [sectionCard],
  weak_concepts: [weakConcept],
  review_due: [{ ...weakConcept, concept_tag: 'a1.vocabulary.review-greetings' }],
  graduation: {
    current_level: 'A1',
    next_level: 'A2',
    overall_readiness: 44,
    eligible_to_graduate: false,
    mastered_sections: [],
    weak_sections: ['Vocabulary and Expressions'],
    missing_requirements: ['Grammar Essentials: Practice articles'],
    next_steps: ['Practice articles'],
  },
}

const recommendation = {
  title: 'Review greetings',
  concept_tag: 'a1.vocabulary.greetings',
  section_key: 'vocabulary',
  route: '/vocabulary',
  reason: 'Chosen from weak current-level concepts.',
  lesson_shape: 'consolidation',
  shape_reason: 'Several weak items — consolidate before new material.',
  provider: 'fallback',
  model: 'built-in',
  source: 'progress_engine',
}

const dailyPlan = {
  date: '2026-06-03',
  level: 'A1',
  title: "Today's Greek Plan",
  steps: ['Review Greetings.', 'Practice five examples.', 'Complete one balanced A1 task.'],
  source: 'fallback',
  cached: false,
}

const greeting = { id: 1, question: 'Τι κάνεις;', question_en: 'How are you?' }

const retention = {
  streak: 4,
  longest_streak: 6,
  freezes_available: 1,
  active_today: false,
  at_risk: true,
  daily_goal: 'clear_due',
  daily_goal_label: 'Clear your due reviews',
  goal_met_today: false,
  milestones_reached: [3],
  next_milestone: 7,
  today_event: {},
  nudge: 'Keep your 4-day streak — a 2-minute win locks it in.',
  pool: { milestone: 'A1', required_examples: 50, accumulated: 12, average_score: 88, complete: false },
}

const quickPick = {
  mode: 'quick',
  estimated_minutes: 2,
  kind: 'review',
  title: 'Rescue 1 due review',
  concept_tag: 'a1.vocabulary.review-greetings',
  section_key: 'vocabulary',
  reason: 'Two minutes to keep words from slipping.',
}

const homeSnapshot = {
  ...progress,
  recommended_practice: recommendation,
  daily_plan: dailyPlan,
  greeting,
  retention,
  quick_pick: quickPick,
  source: 'snapshot',
  status: 'ok',
}

const grammarSection = {
  key: 'grammar',
  title: 'Grammar Essentials',
  provider: 'fallback',
  items: [{
    concept_tag: 'a1.grammar.articles',
    title: 'Modern Greek articles',
    description: 'Use definite and indefinite articles.',
    status: 'learning',
    progress: 42,
    examples: [{ greek: 'ο φίλος', english: 'the friend' }],
    recent_attempts: [{ score: 70, skill_type: 'grammar' }],
    next_recommended_exercise: { label: 'Practice articles' },
    route: '/grammar',
  }],
}

function renderDashboard() {
  return render(
    <MemoryRouter>
      <AppProvider>
        <CurriculumDashboard />
      </AppProvider>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  vi.clearAllMocks()
  resetDashboardCache()
  apiMock.health.mockResolvedValue({ llm: { provider: 'deepseek', available: false } })
  apiMock.vocabulary.mockResolvedValue({})
  apiMock.alphabet.mockResolvedValue([])
  apiMock.progress.mockResolvedValue({ total_sessions: 0 })
  apiMock.settings.mockResolvedValue({})
  apiMock.home.mockResolvedValue(homeSnapshot)
  apiMock.curriculumProgress.mockResolvedValue(progress)
  apiMock.curriculumRecommendations.mockResolvedValue({
    level: 'A1',
    recommended_practice: recommendation,
    weak_concepts: [weakConcept],
    review_due: [weakConcept],
    daily_plan: dailyPlan,
    status: 'ok',
  })
  apiMock.dailyPlan.mockResolvedValue(dailyPlan)
  apiMock.refreshDailyPlan.mockResolvedValue({ ...dailyPlan, cached: false, steps: ['Refresh weak grammar.'] })
  apiMock.curriculumSection.mockImplementation((key) => Promise.resolve(
    key === 'grammar'
      ? grammarSection
      : { key, title: 'Overview', items: progress.section_cards, provider: 'fallback' },
  ))
  apiMock.homeGreeting.mockResolvedValue(greeting)
  apiMock.answerHome.mockResolvedValue({ status: 'saved' })
  apiMock.startRecommendedLesson.mockResolvedValue({ practice: { id: 7 }, source: 'fallback' })
  apiMock.getRemediation.mockResolvedValue({
    concept_tag: weakConcept.concept_tag,
    section_key: 'vocabulary',
    items: [
      { id: '1', prompt: 'Say it.', greek: 'γειά', english: 'hello', answer: 'γειά' },
      { id: '2', prompt: 'Choose it.', greek: 'χαίρετε', english: 'hello', answer: 'χαίρετε' },
    ],
  })
  apiMock.startLevelCheck.mockResolvedValue({
    id: 3,
    level: 'A1',
    next_level: 'A2',
    tasks: [{ id: 'speaking:a1', skill_type: 'speaking', concept_tag: 'a1.speaking.short-roleplay', prompt: 'Say hello.', greek: 'γειά', english: 'hello' }],
  })
  apiMock.submitLevelCheck.mockResolvedValue({
    score: 82,
    eligible_to_graduate: false,
    missing_requirements: ['Repair weak concepts.'],
  })
  apiMock.quickStart.mockResolvedValue({
    exercises: [{ type: 'choose_meaning', greek: 'γεια', english: 'hello', prompt: 'γεια', answer: 'hello', choices: ['hello', 'water', 'today'] }],
    concept_tag: 'a1.vocabulary.review-greetings',
    section_key: 'vocabulary',
  })
  apiMock.quickComplete.mockResolvedValue({
    ok: true,
    score: 100,
    retention: { ...retention, streak: 5, active_today: true, goal_met_today: true, today_event: { changed: true, streak: 5, date: '2026-06-04', new_milestone: null } },
  })
  apiMock.setDailyGoal.mockResolvedValue({ daily_goal: 'quick', label: 'Do one quick 2-minute session' })
})

describe('CurriculumDashboard', () => {
  it('renders dashboard loading data, progress cards, weak panels, and fallback provider display', async () => {
    renderDashboard()

    expect(await screen.findByTestId('curriculum-dashboard')).toBeTruthy()
    expect(screen.getByTestId('dashboard-hero')).toBeTruthy()
    expect(screen.getByTestId('dashboard-hero')).toHaveTextContent('Review greetings')
    expect(screen.getByTestId('dashboard-hero')).toHaveTextContent('Consolidation')
    expect(screen.getByTestId('curriculum-section-card')).toHaveTextContent('Grammar Essentials')
    expect(screen.getByTestId('weak-concepts-panel')).toHaveTextContent('Greetings')
    expect(screen.getByTestId('review-due-list')).toHaveTextContent('Due today')
    expect(screen.getByTestId('daily-plan-card')).toHaveTextContent("Today's Greek Plan")
    expect(screen.getByTestId('graduation-checklist')).toHaveTextContent('In progress')
    expect(apiMock.home).toHaveBeenCalledTimes(1)
    expect(apiMock.curriculumProgress).not.toHaveBeenCalled()
    expect(apiMock.curriculumRecommendations).not.toHaveBeenCalled()
    expect(apiMock.dailyPlan).not.toHaveBeenCalled()
  })

  it('loads a section tab and renders concept detail', async () => {
    renderDashboard()
    await screen.findByTestId('curriculum-dashboard')

    fireEvent.click(screen.getByRole('button', { name: 'Grammar' }))

    expect(await screen.findByTestId('section-detail')).toHaveTextContent('Modern Greek articles')
    expect(apiMock.curriculumSection).toHaveBeenCalledWith('grammar')
  })

  it('starts a recommended lesson and refreshes the daily plan', async () => {
    renderDashboard()
    await screen.findByTestId('curriculum-dashboard')

    fireEvent.click(screen.getByRole('button', { name: /Study next/i }))
    expect(await screen.findByTestId('recommended-started')).toHaveTextContent('Lesson queued')
    expect(apiMock.startRecommendedLesson).toHaveBeenCalledWith({
      concept_tag: 'a1.vocabulary.greetings',
      section_key: 'vocabulary',
    })

    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await waitFor(() => expect(apiMock.refreshDailyPlan).toHaveBeenCalled())
    expect(await screen.findByText('Refresh weak grammar.')).toBeTruthy()
  })

  it('requests remediation from the weak concepts panel', async () => {
    renderDashboard()
    await screen.findByTestId('curriculum-dashboard')

    fireEvent.click(within(screen.getByTestId('weak-concepts-panel')).getByRole('button', { name: 'Review' }))

    expect(await screen.findByTestId('remediation-items')).toHaveTextContent('γειά')
    expect(apiMock.getRemediation).toHaveBeenCalledWith(expect.objectContaining({
      concept_tag: 'a1.vocabulary.greetings',
      section_key: 'vocabulary',
    }))
  })

  it('runs the inline level-check flow', async () => {
    renderDashboard()
    await screen.findByTestId('curriculum-dashboard')

    fireEvent.click(screen.getByRole('button', { name: 'Level check' }))
    expect(await screen.findByTestId('level-check-panel')).toHaveTextContent('Say hello.')

    fireEvent.click(screen.getByRole('button', { name: 'Submit level check' }))
    expect(await screen.findByTestId('level-check-result')).toHaveTextContent('82% overall')
    expect(apiMock.submitLevelCheck).toHaveBeenCalledWith(expect.objectContaining({ check_id: 3 }))
  })

  it('shows the streak, daily goal and quick-win, and runs a low-floor session', async () => {
    renderDashboard()
    await screen.findByTestId('curriculum-dashboard')

    const rail = screen.getByTestId('retention-rail')
    expect(rail).toHaveTextContent('4')
    expect(rail).toHaveTextContent('day streak')
    expect(rail).toHaveTextContent('1 freeze')
    expect(rail).toHaveTextContent('12/50 mastery examples')

    // Quick-win low-floor session: open, answer, save.
    fireEvent.click(screen.getByTestId('quick-win-cta'))
    fireEvent.click(await screen.findByRole('button', { name: 'hello' }))
    fireEvent.click(await screen.findByRole('button', { name: /Finish/ }))
    fireEvent.click(await screen.findByRole('button', { name: /Save & close/ }))

    await waitFor(() => expect(apiMock.quickComplete).toHaveBeenCalledWith(expect.objectContaining({
      concept_tag: 'a1.vocabulary.review-greetings',
      section_key: 'vocabulary',
    })))
  })

  it('changes the mastery-based daily goal', async () => {
    renderDashboard()
    await screen.findByTestId('curriculum-dashboard')

    fireEvent.change(within(screen.getByTestId('retention-rail')).getByRole('combobox'), { target: { value: 'quick' } })
    await waitFor(() => expect(apiMock.setDailyGoal).toHaveBeenCalledWith('quick'))
  })

  it('renders an error state when progress is unavailable', async () => {
    apiMock.home.mockRejectedValue(new Error('progress unavailable'))
    renderDashboard()

    expect(await screen.findByText(/Curriculum dashboard unavailable/)).toBeTruthy()
  })
})
