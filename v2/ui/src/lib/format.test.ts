import { describe, expect, it } from 'vitest'
import { dateTime, day, pct, price } from './format'

describe('format', () => {
  it('shows prices with paise', () => expect(price(1607.9)).toBe('₹1,607.90'))
  it('formats percentages', () => {
    expect(pct(15.74)).toBe('15.7%')
    expect(pct(85, 0)).toBe('85%')
  })
  it('formats dates in India time', () => {
    expect(dateTime('2026-11-17T15:25:00+05:30')).toBe('17 Nov 2026, 3:25 pm IST')
    expect(dateTime('2026-12-05T06:22:00Z')).toBe('5 Dec 2026, 11:52 am IST')
    expect(day('2026-11-17T15:25:00+05:30')).toContain('2026')
  })
})

describe('more formats', () => {
  it('shows rupees, months, signs and month names', async () => {
    const { ago, monthYear, months, rupees, signed, whole } = await import('./format')
    expect(rupees(83333.3)).toBe('₹83,333')
    expect(whole(22427.4)).toBe('22,427')
    expect([months(null), months(4.12), months(18)]).toEqual(['–', '4.1 mo', '1.5 yrs'])
    expect([signed(13.2), signed(-31)]).toEqual(['+13%', '−31%'])
    expect(monthYear('2020-03-23')).toMatch(/Mar.*2020/)
    const now = new Date('2026-12-05T12:00:00Z')
    expect(ago('2026-12-05T11:59:30Z', now)).toBe('just now')
    expect(ago('2026-12-05T11:30:00Z', now)).toBe('30 minutes ago')
    expect(ago('2026-12-05T11:00:00Z', now)).toBe('1 hour ago')
    expect(ago('2026-12-05T07:00:00Z', now)).toBe('5 hours ago')
    expect(ago('2026-12-01T12:00:00Z', now)).toBe('4 days ago')
    expect(ago('2026-12-06T12:00:00Z', now)).toBe('just now')
  })
  it('shows rupees in lakhs, crores and lakh crores, shares and short dates', async () => {
    const { crores, shares, shortDay } = await import('./format')
    expect([crores(null), crores(45e5), crores(7543e7), crores(19.3e12)]).toEqual(['–', '₹45 L', '₹7,543 Cr', '₹19.3 L Cr'])
    expect([shares(12.3e5), shares(1.2e7)]).toEqual(['12.3 L', '1.2 Cr'])
    expect(shortDay('2026-09-30')).toMatch(/30 Sept? 2026/)
  })
})
