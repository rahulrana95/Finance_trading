import { render, renderHook, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { useAuth } from '../auth/AuthContext'
import { MemoryRouter } from 'react-router-dom'
import { AuthProvider } from '../auth/AuthContext'
import { Layout } from './Layout'
import { Card, State } from './ui'

describe('State', () => {
  it('shows loading, then an error, then an empty note, then the content', () => {
    const { rerender } = render(<State loading>content</State>)
    expect(screen.getByRole('status')).toHaveTextContent('Loading')
    rerender(<State loading={false} error="Broken">content</State>)
    expect(screen.getByRole('alert')).toHaveTextContent('Broken')
    rerender(<State loading={false} empty="Nothing here.">content</State>)
    expect(screen.getByText('Nothing here.')).toBeInTheDocument()
    rerender(<State loading={false}>content</State>)
    expect(screen.getByText('content')).toBeInTheDocument()
  })
})

describe('useAuth', () => {
  it('refuses to work outside its provider', () => {
    expect(() => renderHook(() => useAuth())).toThrow('useAuth must be used inside AuthProvider')
  })
})

describe('Card', () => {
  it('has no heading row when it has no title or side note', () => {
    const { container } = render(<Card>body</Card>)
    expect(container.querySelector('.card-head')).toBeNull()
    expect(screen.getByText('body')).toBeInTheDocument()
  })
})

describe('Layout', () => {
  it('marks only the page you are on in the menu', () => {
    render(
      <MemoryRouter initialEntries={['/elsewhere']}>
        <AuthProvider>
          <Layout />
        </AuthProvider>
      </MemoryRouter>,
    )
    expect(screen.getByRole('link', { name: /^Drawdown Reversion/ })).not.toHaveClass('on')
  })
})
