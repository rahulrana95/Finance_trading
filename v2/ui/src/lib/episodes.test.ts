import { describe, expect, it } from 'vitest'
import type { DayClose } from '../api/types'
import { closeOn, episodes, matchWord, moveWithNifty } from './episodes'
import { addDays } from './signals'

const series = (values: number[], start = '2020-01-01'): DayClose[] => values.map((close, i) => ({ day: addDays(start, i), close }))

describe('episodes', () => {
  it('finds a fall, its low and the day it got back, then one that is not back yet', () => {
    const closes = series([100, 100, 75, 70, 85, 101, 102, 80, 79])
    const [first, second] = episodes(closes)
    expect(first).toEqual({ peak: '2020-01-02', low: '2020-01-04', back: '2020-01-06', depthPct: 30.000000000000004, lowToBackMonths: 0.1 })
    expect(second).toMatchObject({ peak: '2020-01-07', low: '2020-01-09', back: null, lowToBackMonths: null })
    expect(episodes(closes, 50)).toEqual([])
  })
})

describe('closeOn', () => {
  it('uses the last close on or before the day, and the first close before the series', () => {
    const closes = series([1, 2, 3])
    expect(closeOn(closes, '2020-01-02')).toBe(2)
    expect(closeOn(closes, '2020-02-01')).toBe(3)
    expect(closeOn(closes, '2019-01-01')).toBe(1)
  })
})

describe('moveWithNifty', () => {
  const nifty = series(Array.from({ length: 400 }, (_, i) => 1000 * (1 + 0.1 * Math.sin(i / 9)) * (i > 300 && i < 340 ? 0.85 : 1)))
  it('measures weekly moves against Nifty and lists Nifty falls of 10%+', () => {
    const stock = nifty.map((c) => ({ ...c, close: c.close * 2 - 1000 }))
    const move = moveWithNifty(stock, nifty)!
    expect(move.match).toBeGreaterThan(0.95)
    expect(move.swing).toBeGreaterThan(1.5)
    expect(move.onDown).toBeGreaterThan(1)
    expect(move.onUp).toBeGreaterThan(1)
    expect(move.falls.length).toBeGreaterThan(0)
    expect(move.falls[0]!.stockPct).toBeLessThan(move.falls[0]!.niftyPct)
  })
  it('gives nothing without prices or without both up and down weeks', () => {
    expect(moveWithNifty([], nifty)).toBeUndefined()
    expect(moveWithNifty(nifty, [])).toBeUndefined()
    const rising = series(Array.from({ length: 50 }, (_, i) => 100 + i))
    expect(moveWithNifty(rising, rising)).toBeUndefined()
  })
  it('reports no match for a stock that never moves', () => {
    const flat = nifty.map((c) => ({ ...c, close: 50 }))
    expect(moveWithNifty(flat, nifty)!.match).toBe(0)
  })
  it('puts the match in words', () => {
    expect([matchWord(0.7), matchWord(0.5), matchWord(0.2)]).toEqual(['closely', 'partly', 'loosely'])
  })
})
