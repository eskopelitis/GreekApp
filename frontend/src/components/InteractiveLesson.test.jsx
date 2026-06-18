import { describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import InteractiveLesson from './InteractiveLesson'

vi.mock('../utils/speech', () => ({
  getOrFetchTTS: vi.fn(() => Promise.resolve(null)),
  playGreekReference: vi.fn(() => Promise.resolve()),
  playReference: vi.fn(() => Promise.resolve()),
}))

vi.mock('../hooks/useAudio', () => ({
  useAudio: () => ({
    isRecording: false,
    duration: 0,
    startRecording: vi.fn(),
    stopRecording: vi.fn(),
  }),
}))

describe('InteractiveLesson', () => {
  it('gives onboarding learners an immediate correct result without the mic', async () => {
    render(
      <InteractiveLesson
        completing={false}
        onComplete={vi.fn()}
        loadExercises={() => Promise.resolve({
          exercises: [{
            type: 'warmup_recognition',
            prompt: 'hello = hello',
            answer: 'I recognize it',
            choices: ['I recognize it'],
            counts_for_mastery: false,
            feedback: 'First win.',
          }],
        })}
      />,
    )

    expect(await screen.findByText('hello = hello')).toBeTruthy()
    expect(screen.queryByText('Record')).toBeNull()

    fireEvent.click(screen.getByRole('button', { name: 'I recognize it' }))

    expect(await screen.findByText('First win.')).toBeTruthy()
    expect(screen.getByRole('button', { name: /Analyze performance/ })).toBeTruthy()
  })

  it('checks a multiple-choice tap immediately without a separate round-trip step', async () => {
    render(
      <InteractiveLesson
        completing={false}
        onComplete={vi.fn()}
        loadExercises={() => Promise.resolve({
          exercises: [{
            type: 'choose_meaning',
            greek: 'γεια',
            prompt: 'γεια',
            answer: 'hello',
            choices: ['hello', 'city', 'today'],
          }],
        })}
      />,
    )

    expect(await screen.findByText('What does this mean?')).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Check' })).toBeNull()

    fireEvent.click(screen.getByRole('button', { name: 'hello' }))

    expect(await screen.findByText('Correct.')).toBeTruthy()
    expect(screen.getByRole('button', { name: /Analyze performance/ })).toBeTruthy()
    expect(screen.queryByRole('button', { name: 'Check' })).toBeNull()
  })

  it('renders the story shape with an input passage and shows the shape label', async () => {
    render(
      <InteractiveLesson
        completing={false}
        onComplete={vi.fn()}
        loadExercises={() => Promise.resolve({
          lesson_shape: 'story',
          shape_reason: 'Time for input — a short story builds comprehension.',
          exercises: [
            { type: 'learn', story: true, greek: 'Γεια σου, τι κάνεις;', english: 'Hi, how are you?', note: 'Read for meaning.' },
            { type: 'choose_meaning', greek: 'γεια', prompt: 'γεια', answer: 'hello', choices: ['hello', 'city'] },
          ],
        })}
      />,
    )

    expect(await screen.findByText('Γεια σου, τι κάνεις;')).toBeTruthy()
    expect(screen.getByText('Read for meaning')).toBeTruthy()
    expect(screen.getByText(/Story . input/)).toBeTruthy()
  })

  it('scores a dictation answer with accent tolerance', async () => {
    render(
      <InteractiveLesson
        completing={false}
        onComplete={vi.fn()}
        loadExercises={() => Promise.resolve({
          exercises: [{ type: 'dictation', greek: 'καλημέρα', english: 'good morning', answer: 'καλημέρα', mastery_dimension: 'listening_mastery' }],
        })}
      />,
    )

    const input = await screen.findByPlaceholderText(/Type the Greek/)
    fireEvent.change(input, { target: { value: 'καλημερα' } }) // no accent
    fireEvent.click(screen.getByRole('button', { name: 'Check' }))

    expect(await screen.findByText('Correct.')).toBeTruthy()
  })

  it('completes a match_pairs exercise when all pairs are matched', async () => {
    render(
      <InteractiveLesson
        completing={false}
        onComplete={vi.fn()}
        loadExercises={() => Promise.resolve({
          exercises: [{
            type: 'match_pairs',
            mastery_dimension: 'vocabulary_mastery',
            pairs: [{ greek: 'γεια', english: 'hi' }, { greek: 'νερό', english: 'water' }],
          }],
        })}
      />,
    )

    fireEvent.click(await screen.findByRole('button', { name: 'γεια' }))
    fireEvent.click(screen.getByRole('button', { name: 'hi' }))
    fireEvent.click(screen.getByRole('button', { name: 'νερό' }))
    fireEvent.click(screen.getByRole('button', { name: 'water' }))

    expect(await screen.findByText(/Pairs matched/)).toBeTruthy()
  })

  it('renders the remaining new receptive and spoken exercise types', async () => {
    render(
      <InteractiveLesson
        completing={false}
        onComplete={vi.fn()}
        loadExercises={() => Promise.resolve({
          exercises: [
            {
              type: 'picture_choice',
              onboarding_order: 1,
              prompt: 'coffee',
              answer: 'καφές',
              choices: ['καφές', 'νερό'],
              mastery_dimension: 'vocabulary_mastery',
            },
            {
              type: 'dialogue_cloze',
              onboarding_order: 2,
              dialogue: ['- Καλημέρα.', '- _____ έναν καφέ;'],
              answer: 'Θέλω',
              choices: ['Θέλω', 'Είσαι'],
              mastery_dimension: 'grammar_mastery',
            },
            {
              type: 'comprehension',
              onboarding_order: 3,
              passage_el: 'Η Μαρία θέλει καφέ.',
              prompt: 'Τι θέλει η Μαρία;',
              answer: 'καφέ',
              choices: ['καφέ', 'νερό'],
              mastery_dimension: 'reading_mastery',
            },
            {
              type: 'shadow',
              onboarding_order: 4,
              greek: 'Καλημέρα',
              english: 'Good morning',
              mastery_dimension: 'pronunciation_mastery',
            },
          ],
        })}
      />,
    )

    expect(await screen.findByText('Pick the Greek word')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'καφές' }))
    expect(await screen.findByText('Correct.')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Continue/ }))

    expect(await screen.findByText('Complete the reply')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Θέλω' }))
    expect(await screen.findByText('Correct.')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Continue/ }))

    expect(await screen.findByText('Read, then answer')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'καφέ' }))
    expect(await screen.findByText('Correct.')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Continue/ }))

    expect(await screen.findByText('Shadow the line — speak along as it plays')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Shadow' })).toBeTruthy()
  })
})
