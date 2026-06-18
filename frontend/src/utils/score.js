// Client-side scoring helpers shared by the lesson + quick-session renderers.
// Mirrors backend pipeline/exercise_types.normalize so dictation scores the same
// way offline (instant) as the server endpoint would.

export function normalizeStrong(text) {
  return String(text || '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '') // strip combining accent marks
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

// Accent- and case-tolerant exact match (dictation / typed cloze).
export function dictationCorrect(response, answer, variants = []) {
  const r = normalizeStrong(response)
  if (!r) return false
  const targets = new Set([answer, ...(variants || [])].map(normalizeStrong))
  return targets.has(r)
}
