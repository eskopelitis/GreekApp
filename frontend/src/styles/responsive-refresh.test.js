import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'

const css = readFileSync(join(process.cwd(), 'src/styles/aegean-future.css'), 'utf8')

describe('fast responsive refresh CSS', () => {
  it('defines the shared motion tokens used by fast interactions', () => {
    expect(css).toContain('--motion-instant: 80ms')
    expect(css).toContain('--motion-fast: 120ms')
    expect(css).toContain('--motion-page: 140ms')
    expect(css).toContain('--ease-out: cubic-bezier(0.22, 1, 0.36, 1)')
  })

  it('provides mobile bottom nav, more sheet, and practice-card transitions', () => {
    expect(css).toContain('.bottom-nav')
    expect(css).toContain('.more-sheet.open')
    expect(css).toContain('.practice-card.is-exiting')
    expect(css).toContain('grid-template-columns: repeat(6, minmax(0, 1fr))')
  })

  it('removes slide and scale transforms in reduced-motion mode', () => {
    expect(css).toContain('@media (prefers-reduced-motion: reduce)')
    expect(css).toContain('.practice-card.is-exiting')
    expect(css).toContain('transform: none !important')
  })
})
