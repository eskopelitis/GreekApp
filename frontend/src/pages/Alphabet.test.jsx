import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'

vi.mock('../utils/speech', () => ({
  playReference: vi.fn(() => Promise.resolve({ engine: 'server' })),
  stopAllPlayback: vi.fn(),
}))
import { playReference } from '../utils/speech'
import { LetterModal } from './Alphabet'

const LETTER = {
  letter: 'Α',
  name: 'Alpha',            // English label — must NEVER be spoken
  ipa: 'a',
  romanized: 'a',
  description: 'open vowel',
  example_word: 'αγάπη',    // Greek example — spoken by the example button
  example_meaning: 'love',
}

beforeEach(() => { playReference.mockClear() })

describe('Alphabet LetterModal audio', () => {
  it('the "sound" button speaks the Greek letter glyph, not the English name', () => {
    render(<LetterModal letter={LETTER} onClose={() => {}} />)
    fireEvent.click(screen.getByTestId('play-alpha-sound:Alpha'))
    expect(playReference).toHaveBeenCalledWith(expect.objectContaining({ text: 'Α' }))
    // Never the English label.
    expect(playReference).not.toHaveBeenCalledWith(expect.objectContaining({ text: 'Alpha' }))
  })

  it('the "example" button speaks the Greek example word, not its English meaning', () => {
    render(<LetterModal letter={LETTER} onClose={() => {}} />)
    fireEvent.click(screen.getByTestId('play-alpha-word:Alpha'))
    expect(playReference).toHaveBeenCalledWith(expect.objectContaining({ text: 'αγάπη' }))
    expect(playReference).not.toHaveBeenCalledWith(expect.objectContaining({ text: 'love' }))
  })
})
