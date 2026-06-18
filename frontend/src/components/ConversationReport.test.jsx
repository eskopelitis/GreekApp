import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'

vi.mock('../utils/speech', () => ({
  playReference: vi.fn(() => Promise.resolve({ engine: 'server' })),
  stopAllPlayback: vi.fn(),
}))
import { playReference } from '../utils/speech'
import ConversationReport from './ConversationReport'

const CONVO = {
  persona: 'Eleni',
  overall_score: 80,
  report: { summary_el: 'Καλή δουλειά', summary_en: 'Good job' },
  turns: [
    { role: 'bot', text_el: 'Καλημέρα! Τι θα ήθελες;', text_en: 'Good morning! What would you like?' },
    { role: 'user', text_el: 'Έναν καφέ', text_en: 'A coffee', pron_score: 77 },
  ],
}

beforeEach(() => { playReference.mockClear() })

describe('ConversationReport transcript replay', () => {
  it('replays the bot line using its Greek field (text_el), never the English gloss', () => {
    render(<ConversationReport conversation={CONVO} />)
    fireEvent.click(screen.getByTestId('play-report-turn:0'))
    expect(playReference).toHaveBeenCalledWith(
      expect.objectContaining({ text: 'Καλημέρα! Τι θα ήθελες;', kind: 'bot_reply' })
    )
    expect(playReference).not.toHaveBeenCalledWith(
      expect.objectContaining({ text: 'Good morning! What would you like?' })
    )
  })

  it('does not render a replay button for the learner\'s own turns', () => {
    render(<ConversationReport conversation={CONVO} />)
    expect(screen.queryByTestId('play-report-turn:1')).toBeNull()
  })
})
