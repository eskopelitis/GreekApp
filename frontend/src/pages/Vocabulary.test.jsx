import { act } from 'react'
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'

const apiMock = vi.hoisted(() => ({
  dueWords: vi.fn(),
  recordPractice: vi.fn(),
  recordCurriculumAttempt: vi.fn(),
  getRemediation: vi.fn(),
}))

const vocabularyMock = vi.hoisted(() => ({
  greetings: [
    { greek: 'γειά', english: 'hello', transliteration: 'geia', ipa: 'ja', difficulty: 1 },
    { greek: 'όχι', english: 'no', transliteration: 'ochi', ipa: 'oxi', difficulty: 1 },
  ],
}))

vi.mock('../api', () => ({
  default: apiMock,
  api: apiMock,
}))

vi.mock('../store', () => ({
  useApp: () => ({
    state: {
      vocabulary: vocabularyMock,
    },
  }),
}))

vi.mock('../utils/speech', () => ({
  playReference: vi.fn(() => Promise.resolve({ engine: 'server' })),
  stopAllPlayback: vi.fn(),
}))

import { playReference } from '../utils/speech'
import Vocabulary from './Vocabulary'

async function renderVocabulary() {
  const view = render(<Vocabulary />)
  await act(async () => {})
  return view
}

beforeEach(() => {
  vi.useFakeTimers()
  apiMock.dueWords.mockResolvedValue([])
  apiMock.recordPractice.mockResolvedValue({})
  apiMock.recordCurriculumAttempt.mockResolvedValue({})
  apiMock.getRemediation.mockResolvedValue({ items: [] })
  playReference.mockClear()
})

afterEach(() => {
  vi.clearAllTimers()
  vi.useRealTimers()
  vi.clearAllMocks()
})

describe('Vocabulary practice flow', () => {
  it('resets revealed and scored state before rendering the next word', async () => {
    await renderVocabulary()

    expect(screen.getByText('γειά')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /reveal/i }))
    expect(screen.getByText('hello')).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: /easy/i }))
    expect(screen.getByTestId('vocab-practice-card')).toHaveClass('is-exiting')

    await act(async () => {
      vi.advanceTimersByTime(130)
    })

    expect(screen.getByText('όχι')).toBeInTheDocument()
    expect(screen.queryByText('hello')).not.toBeInTheDocument()
    expect(screen.getByTestId('vocab-practice-card')).not.toHaveClass('is-revealed')
    expect(screen.getByRole('button', { name: /reveal/i })).toBeEnabled()
  })

  it('passes the exact Greek word to the vocabulary audio button', async () => {
    await renderVocabulary()

    await act(async () => {
      fireEvent.click(screen.getByTestId('play-vocab:γειά'))
    })

    expect(playReference).toHaveBeenCalledWith(
      expect.objectContaining({
        text: 'γειά',
        itemId: 'vocab:γειά',
        kind: 'word',
      })
    )
  })

  it('records practice in the background without waiting before advancing', async () => {
    await renderVocabulary()

    fireEvent.click(screen.getByRole('button', { name: /reveal/i }))
    fireEvent.click(screen.getByRole('button', { name: /good/i }))

    expect(apiMock.recordPractice).toHaveBeenCalledWith({
      word: 'γειά',
      score: 75,
      category: 'greetings',
    })
    expect(screen.getByTestId('vocab-practice-card')).toHaveClass('is-exiting')
  })
})
