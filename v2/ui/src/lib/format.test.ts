import { describe, expect, it } from 'vitest'
import { dateTime, day, pct, price } from './format'

describe('format', () => {
  it('shows prices with paise', () => expect(price(1607.9)).toBe('₹1,607.90'))
  it('formats percentages', () => {
    expect(pct(15.74)).toBe('15.7%')
    expect(pct(85, 0)).toBe('85%')
  })
  it('formats dates in India time', () => {
    expect(dateTime('2026-11-17T15:25:00+05:30')).toContain('15:25')
    expect(day('2026-11-17T15:25:00+05:30')).toContain('2026')
  })
})
