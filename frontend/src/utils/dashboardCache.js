/**
 * Module-level cache for the CEFR / curriculum dashboard.
 *
 * The dashboard reads a deterministic backend snapshot and keeps the last
 * successful payload in memory. Because the dashboard component remounts every
 * time the user navigates away and back, this cache lets a remount render
 * instantly while a silent refresh keeps the data fresh.
 *
 * This singleton survives component unmount/remount for the lifetime of the
 * SPA session, so a remount can render instantly from the last good payload
 * while a silent background refresh keeps the data fresh.
 */
const dashboardCache = {
  // Main overview payload
  progress: null,
  recommendations: null,
  dailyPlan: null,
  // Home greeting (talking avatar question)
  greeting: null,
  greetingLoaded: false,
  // Per-section detail keyed by section/tab key
  sections: {},
  // True once the first successful overview load has happened
  loaded: false,
}

export function hasOverview() {
  return dashboardCache.loaded
}

/** Clear all cached dashboard data (used by tests and on hard refresh). */
export function resetDashboardCache() {
  dashboardCache.progress = null
  dashboardCache.recommendations = null
  dashboardCache.dailyPlan = null
  dashboardCache.greeting = null
  dashboardCache.greetingLoaded = false
  dashboardCache.sections = {}
  dashboardCache.loaded = false
}

export function setOverview({ progress, recommendations, dailyPlan }) {
  dashboardCache.progress = progress
  dashboardCache.recommendations = recommendations
  dashboardCache.dailyPlan = dailyPlan
  dashboardCache.loaded = true
}

export function setDailyPlan(plan) {
  dashboardCache.dailyPlan = plan
}

export function setGreeting(greeting) {
  dashboardCache.greeting = greeting
  dashboardCache.greetingLoaded = true
}

export function setSection(key, section) {
  dashboardCache.sections[key] = section
}

export function getSection(key) {
  return dashboardCache.sections[key] || null
}

export default dashboardCache
