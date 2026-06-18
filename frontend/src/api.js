const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(BASE + path, options)
  if (!res.ok) {
    const err = await res.text()
    throw new Error(err || `HTTP ${res.status}`)
  }
  return res.json()
}

export const api = {
  health: () => request('/health'),
  alphabet: () => request('/alphabet'),
  vocabulary: (cat) => request(cat ? `/vocabulary/${cat}` : '/vocabulary'),
  phrases: () => request('/phrases'),
  sentences: () => request('/sentences'),
  grammar: () => request('/grammar'),
  grammarSection: (s) => request(`/grammar/${s}`),
  pronunciationRules: () => request('/pronunciation-rules'),
  progress: () => request('/progress'),
  progressionStatus: () => request('/progression/next'),
  dueWords: () => request('/review/due'),
  settings: () => request('/settings'),
  updateSettings: (data) => request('/settings', {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  recordPractice: (data) => request('/practice', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  getFeedback: (data) => request('/feedback', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  tutorContext: () => request('/tutor/context'),
  generatePractice: (data) => request('/tutor/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  recommendNextSteps: () => request('/tutor/recommend', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  }),
  generatedPractices: () => request('/tutor/practices'),
  completeGeneratedPractice: (id) => request(`/tutor/practices/${id}/complete`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  }),
  async analyzePronunciation(audioBlob, word, wordIpa = '', category = 'general') {
    const form = new FormData()
    form.append('audio', audioBlob, 'recording.webm')
    form.append('word', word)
    form.append('word_ipa', wordIpa)
    form.append('category', category)
    form.append('language', 'el')
    const res = await fetch(BASE + '/analyze', { method: 'POST', body: form })
    if (!res.ok) throw new Error(await res.text())
    return res.json()
  },
  async shadowScore(audioBlob, text) {
    const form = new FormData()
    form.append('audio', audioBlob, 'shadow.webm')
    form.append('text', text)
    form.append('language', 'el')
    const res = await fetch(BASE + '/shadow/score', { method: 'POST', body: form })
    if (!res.ok) throw new Error(await res.text())
    return res.json()
  },
  async getTTS(text, options = {}) {
    const res = await fetch(BASE + '/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, ...options }),
    })
    if (!res.ok) return null
    return res.blob()
  },

  // ── Home greeting (talking avatar) ──────────────────────
  home: () => request('/home'),
  homeGreeting: () => request('/home/greeting'),
  answerHome: (id, answer) => request('/home/answer', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, answer }),
  }),

  // ── Adaptive pronunciation ──────────────────────────────
  curriculumProgress: () => request('/curriculum/current/progress'),
  curriculumRecommendations: () => request('/curriculum/current/recommendations'),
  curriculumSection: (sectionKey) => request(`/curriculum/current/section/${sectionKey}`),
  recordCurriculumAttempt: (data) => request('/curriculum/attempts', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  getRemediation: (data) => request('/curriculum/remediation', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  startRecommendedLesson: (data) => request('/curriculum/current/lesson/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  dailyPlan: () => request('/curriculum/current/daily-plan'),
  refreshDailyPlan: () => request('/curriculum/current/daily-plan/refresh', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  }),
  startLevelCheck: () => request('/curriculum/current/level-check/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  }),
  submitLevelCheck: (data) => request('/curriculum/current/level-check/submit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),

  pronunciationNext: (data) => request('/pronunciation/next', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),

  // ── Sentence generator ──────────────────────────────────
  generateSentences: (data) => request('/sentences/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  savedSentences: () => request('/sentences/saved'),

  // ── Conversation ────────────────────────────────────────
  conversationScenarios: () => request('/conversation/scenarios'),
  generateScenarios: (data) => request('/conversation/scenarios/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  startConversation: (data) => request('/conversation/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  async conversationTurn(conversationId, { audioBlob, text } = {}) {
    const form = new FormData()
    if (audioBlob) form.append('audio', audioBlob, 'turn.webm')
    if (text) form.append('text', text)
    form.append('language', 'el')
    const res = await fetch(`${BASE}/conversation/${conversationId}/turn`, {
      method: 'POST',
      body: form,
    })
    if (!res.ok) throw new Error(await res.text())
    return res.json()
  },
  finishConversation: (conversationId) => request(`/conversation/${conversationId}/finish`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  }),
  getConversation: (conversationId) => request(`/conversation/${conversationId}`),
  conversationHistory: () => request('/conversation/history'),

  // ── Media studio (songs + video transcripts) ────────────
  mediaList: (kind) => request(kind ? `/media?kind=${kind}` : '/media'),
  mediaDetail: (id) => request(`/media/${id}`),
  analyzeMedia: (data) => request('/media/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  mediaLessonExercises: (lessonId) => request(`/media/lessons/${lessonId}/exercises`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  }),
  completeMediaLesson: (lessonId, data) => request(`/media/lessons/${lessonId}/complete`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data || {}),
  }),
  deleteMedia: (id) => request(`/media/${id}`, { method: 'DELETE' }),

  // ── Retention: streak, freezes, daily goal, low-floor session ──
  quickStart: (data) => request('/retention/quick/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data || {}),
  }),
  quickComplete: (data) => request('/retention/quick/complete', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data || {}),
  }),
  setDailyGoal: (goal) => request('/retention/goal', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ goal }),
  }),

  // ── Learn Path interactive node lessons ─────────────────
  learnProgress: () => request('/learn/progress'),
  learnPath: () => request('/learn/path'),
  learnNodeLesson: (data) => request('/learn/node/lesson', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
  completeLearnNode: (data) => request('/learn/node/complete', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }),
}

export default api
