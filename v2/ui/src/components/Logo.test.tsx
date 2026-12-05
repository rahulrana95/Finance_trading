import { fireEvent, render } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { Logo, initials } from './Logo'

describe('Logo', () => {
  it('asks the app for the icon, escaping the symbol', () => {
    const { container } = render(<Logo symbol="M&M" name="Mahindra & Mahindra" />)
    expect(container.querySelector('img')?.getAttribute('src')).toBe('/api/logos/M%26M')
  })

  it('shows initials when there is no icon', () => {
    const { container } = render(<Logo symbol="ZZZ" name="tata  motors limited" />)
    fireEvent.error(container.querySelector('img')!)
    expect(container.querySelector('img')).toBeNull()
    expect(container.textContent).toBe('TM')
  })

  it('makes initials from one word or none', () => {
    expect(initials('Infosys')).toBe('I')
    expect(initials(' ')).toBe('')
  })
})
