import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'

// usePlayback (used by PlayButton's parent) drives the real audio layer through
// these two functions — mock them so we can assert payloads and control timing.
vi.mock('../utils/speech', () => ({
  playReference: vi.fn(),
  stopAllPlayback: vi.fn(),
}))
import { playReference } from '../utils/speech'
import PlayButton from './PlayButton'
import { usePlayback } from '../hooks/usePlayback'

// A parent that owns ONE usePlayback instance shared by all its buttons — the
// real-world pattern that gives per-item, mutually-superseding state.
function Harness({ items }) {
  const playback = usePlayback()
  return (
    <div>
      {items.map(it => <PlayButton key={it.itemId} playback={playback} {...it} />)}
    </div>
  )
}

beforeEach(() => { playReference.mockReset() })

describe('PlayButton', () => {
  it('sends the item\'s exact Greek text (not the English gloss)', () => {
    playReference.mockResolvedValue({ engine: 'server' })
    render(<Harness items={[{ text: 'γεια', itemId: 'w1', kind: 'word' }]} />)
    fireEvent.click(screen.getByTestId('play-w1'))
    expect(playReference).toHaveBeenCalledWith(
      expect.objectContaining({ text: 'γεια', itemId: 'w1', kind: 'word' })
    )
  })

  it('shows item-specific loading state (only the clicked item is busy)', () => {
    playReference.mockImplementation(() => new Promise(() => {})) // never resolves
    render(<Harness items={[
      { text: 'γεια', itemId: 'w1' },
      { text: 'όχι', itemId: 'w2' },
    ]} />)
    fireEvent.click(screen.getByTestId('play-w1'))
    expect(screen.getByTestId('play-w1')).toHaveTextContent('…')      // loadingLabel
    expect(screen.getByTestId('play-w2')).toHaveTextContent('▶ Play') // idle label
  })

  it('rapid clicks on two items never leave the first one playing', async () => {
    const resolvers = {}
    playReference.mockImplementation(p => new Promise(res => { resolvers[p.itemId] = res }))
    render(<Harness items={[
      { text: 'γεια', itemId: 'w1' },
      { text: 'όχι', itemId: 'w2' },
    ]} />)

    fireEvent.click(screen.getByTestId('play-w1'))
    fireEvent.click(screen.getByTestId('play-w2'))

    // The first (now stale) request resolves late — it must NOT revive w1's state.
    resolvers['w1']({ engine: 'server' })
    await waitFor(() => {
      expect(screen.getByTestId('play-w1')).toHaveTextContent('▶ Play')
    })
    expect(screen.getByTestId('play-w2')).toHaveTextContent('…') // still the active one
  })

  it('shows a graceful error state when synthesis fails', async () => {
    playReference.mockRejectedValue(new Error('Reference audio is unavailable.'))
    render(<Harness items={[{ text: 'γεια', itemId: 'w1' }]} />)
    fireEvent.click(screen.getByTestId('play-w1'))
    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent('Reference audio is unavailable.')
    })
    // And it falls back to idle, not stuck "playing".
    expect(screen.getByTestId('play-w1')).toHaveTextContent('▶ Play')
  })
})
