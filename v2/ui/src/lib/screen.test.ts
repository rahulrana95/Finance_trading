import { describe, expect, it } from 'vitest'
import { MOCK_SCREEN } from '../api/mock/data'
import type { ScreenRow } from '../api/types'
import { cellOf, demergerNote, oddsFor, rowOdds } from './screen'

const row = (patch: Partial<ScreenRow>): ScreenRow => ({ ...MOCK_SCREEN.rows[1]!, ...patch })

describe('screen helpers', () => {
  it('picks the odds for a fall depth, market state and business group', () => {
    expect(oddsFor(MOCK_SCREEN, 25, true)?.higherAfter12mPct).toBe(65)
    expect(oddsFor(MOCK_SCREEN, 25, false, 'deep')?.higherAfter12mPct).toBe(93)
    expect(oddsFor({ ...MOCK_SCREEN, market: 'deep' }, 40, true)?.events).toBe(120)
    expect(oddsFor(MOCK_SCREEN, 99, true)).toBeUndefined()
    const kpit = MOCK_SCREEN.rows[1]!
    expect(rowOdds(MOCK_SCREEN, kpit)).toBe(oddsFor(MOCK_SCREEN, 40, true))
    expect(cellOf(rowOdds(MOCK_SCREEN, kpit), 20, 12)?.pct).toBe(50)
    expect(cellOf(undefined, 20, 12)).toBeUndefined()
  })
  it('warns only about very large one-day drops', () => {
    expect(demergerNote(row({ worstDayPct: 62 }))).toBe('Fell 62% in one day: check for a demerger or split')
    expect(demergerNote(row({ worstDayPct: 34.9 }))).toBeUndefined()
  })
})
