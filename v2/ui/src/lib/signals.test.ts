import { describe, expect, it } from 'vitest'
import { MOCK_MARKET, MOCK_SCREEN } from '../api/mock/data'
import type { MarketPoint } from '../api/types'
import { addDays, countSince, deepSpans, pointIndex, rise, separateFalls } from './signals'

const p = (day: string, belowPct: number): MarketPoint => ({ day, close: 100, belowPct })

describe('signal helpers', () => {
  it('finds runs of deep market falls', () => {
    const series = [p('2020-01-01', 2), p('2020-01-08', 16), p('2020-01-15', 30), p('2020-01-22', 5), p('2020-01-29', 15)]
    expect(deepSpans(series)).toEqual([{ from: 1, to: 2 }, { from: 4, to: 4 }])
    expect(deepSpans(series, 50)).toEqual([])
    expect(deepSpans(MOCK_MARKET)).toEqual([{ from: 58, to: 71 }])
  })
  it('finds the point on or before a day', () => {
    const series = [p('2020-01-01', 0), p('2020-01-08', 0)]
    expect(pointIndex(series, '2019-12-01')).toBe(0)
    expect(pointIndex(series, '2020-01-05')).toBe(0)
    expect(pointIndex(series, '2020-02-01')).toBe(1)
  })
  it('adds days across months and years', () => {
    expect(addDays('2020-12-30', 3)).toBe('2021-01-02')
    expect(addDays('2020-03-01', -1)).toBe('2020-02-29')
  })
  it('counts signals, separate falls and outcomes since a date', () => {
    expect(countSince(MOCK_SCREEN.signals, '2019-01-01', 'All')).toEqual({ label: 'All', signals: 4, falls: 2, rose20: 2, known: 3 })
    expect(countSince(MOCK_SCREEN.signals, '2026-01-01', 'Recent')).toEqual({ label: 'Recent', signals: 1, falls: 1, rose20: 0, known: 0 })
    expect(countSince([], '2026-01-01', 'None')).toEqual({ label: 'None', signals: 0, falls: 0, rose20: 0, known: 0 })
    expect(separateFalls(['2020-03-12', '2020-03-23', '2020-03-12', '2020-08-01', '2022-06-01'])).toBe(3)
  })
  it('writes a rise with its sign, or a dash when not yet known', () => {
    expect(rise(35.4)).toBe('+35%')
    expect(rise(-4.6)).toBe('-5%')
    expect(rise(0)).toBe('+0%')
    expect(rise(null)).toBe('–')
    expect(rise(undefined)).toBe('–')
  })
})
