import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import Navigation, { MORE_ROUTES, PRIMARY_MOBILE_ROUTES } from './Navigation'

vi.mock('../store', () => ({
  useApp: () => ({
    state: {
      backendStatus: { llm_available: true },
    },
  }),
}))

function renderNavigation() {
  return render(
    <MemoryRouter initialEntries={['/']}>
      <Navigation />
    </MemoryRouter>
  )
}

describe('Navigation', () => {
  it('keeps mobile navigation to five primary routes plus a More trigger', () => {
    renderNavigation()

    expect(PRIMARY_MOBILE_ROUTES.map(route => route.label)).toEqual([
      'Today',
      'Learn',
      'Practice',
      'Video',
      'Progress',
    ])

    const mobileNav = screen.getByRole('navigation', { name: /mobile primary navigation/i })
    expect(within(mobileNav).getAllByRole('link')).toHaveLength(5)
    expect(within(mobileNav).getByRole('button', { name: /open more sections/i })).toBeInTheDocument()
  })

  it('exposes secondary routes through the More sheet', () => {
    renderNavigation()

    fireEvent.click(screen.getByRole('button', { name: /open more sections/i }))

    const sheet = screen.getByLabelText(/secondary navigation/i)
    expect(sheet).toHaveClass('open')
    expect(sheet).toHaveAttribute('aria-hidden', 'false')

    for (const route of MORE_ROUTES) {
      expect(within(sheet).getByText(route.label)).toBeInTheDocument()
    }
  })
})
