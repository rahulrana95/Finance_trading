import { describe, expect, it } from 'vitest'
import { MOCK_SCREEN } from '../api/mock/data'
import type { Screen, ScreenRow, Signal } from '../api/types'
import { basketOf, sortByRules, filterRanked, meterOf, planOf, rank, reasonsOf, scoreOf, sortRanked, trackRecordOf, verdictOf, type Ranked } from './verdict'

const kpit = MOCK_SCREEN.rows[1] as ScreenRow
const row = (patch: Partial<ScreenRow>): ScreenRow => ({ ...kpit, ...patch })
const item = (patch: Partial<ScreenRow>, pct = 90): Ranked => ({ row: row(patch), verdict: 'buy', score: { pct, low: 0, high: 0, events: 1 } })
const signal = (patch: Partial<Signal>): Signal => ({ ...(MOCK_SCREEN.signals[0] as Signal), ...patch })

describe('verdicts', () => {
  it('is Buy at high confidence, Watch for a steady business down 25%+, Avoid otherwise', () => {
    expect(verdictOf(row({ confidence: 'high' }))).toBe('buy')
    expect(verdictOf(row({ confidence: 'low', level: 25 }))).toBe('watch')
    expect(verdictOf(row({ confidence: 'medium', level: 20 }))).toBe('avoid')
    expect(verdictOf(row({ level: 40, quality: { ...kpit.quality, passes: false } }))).toBe('avoid')
  })
  it('scores by the chance of +20% within a year, and zero with no odds', () => {
    expect(scoreOf(MOCK_SCREEN, kpit)).toEqual({ pct: 50, low: 42, high: 56, events: 900 })
    expect(scoreOf({ ...MOCK_SCREEN, odds: [] }, kpit)).toEqual({ pct: 0, low: 0, high: 0, events: 0 })
  })
  it('gives the reasons in plain words for each market', () => {
    const at = (market: Screen['market']) => reasonsOf({ ...MOCK_SCREEN, market }, kpit)[0]
    expect([at('deep'), at('down'), at('fine')]).toEqual(['Market in a deep fall', 'Market in a fall, not deep', 'Market not in a fall'])
    expect(reasonsOf(MOCK_SCREEN, kpit).slice(1)).toEqual(['Steady, growing business', 'Fell 59% from its 1-year high'])
    expect(reasonsOf(MOCK_SCREEN, row({ quality: { ...kpit.quality, passes: false, reasons: [] } }))[1]).toBe('Business not steady')
  })
})

describe('sorting and filtering', () => {
  const items = [item({ symbol: 'A', name: 'Beta', belowPct: 30 }, 80), item({ symbol: 'B', name: 'Alpha', belowPct: 50 }, 80), item({ symbol: 'C', name: 'Gamma', belowPct: 40 }, 95)]
  it('sorts by score, depth and name', () => {
    expect(sortRanked(items, 'score').map((i) => i.row.symbol)).toEqual(['C', 'A', 'B'])
    expect(sortRanked(items, 'below').map((i) => i.row.symbol)).toEqual(['B', 'C', 'A'])
    expect(sortRanked(items, 'name').map((i) => i.row.symbol)).toEqual(['B', 'A', 'C'])
    expect(sortRanked(items, 'name', 'desc').map((i) => i.row.symbol)).toEqual(['C', 'A', 'B'])
  })
  it('sorts by market cap (unknown last), money traded and price, and reverses on request', () => {
    const sized = [item({ symbol: 'A', marketCap: 5e11, tradedValue: 1e9, lastPrice: 10 }, 80), item({ symbol: 'B', marketCap: null, tradedValue: 3e9, lastPrice: 30 }, 80), item({ symbol: 'C', marketCap: 9e11, tradedValue: 2e9, lastPrice: 20 }, 80)]
    expect(sortRanked(sized, 'cap').map((i) => i.row.symbol)).toEqual(['C', 'A', 'B'])
    expect(sortRanked(sized, 'traded').map((i) => i.row.symbol)).toEqual(['B', 'C', 'A'])
    expect(sortRanked(sized, 'price', 'asc').map((i) => i.row.symbol)).toEqual(['A', 'C', 'B'])
  })
  it('breaks ties with the next rule, and keeps the order when every rule ties', () => {
    const tied = [item({ symbol: 'A', size: 'small', name: 'A' }, 80), item({ symbol: 'B', size: 'large', name: 'B' }, 80), item({ symbol: 'C', size: 'mid', name: 'C' }, 90), item({ symbol: 'D', size: '', name: 'D' }, 80)]
    expect(sortByRules(tied, [{ key: 'score', dir: 'desc' }, { key: 'size', dir: 'desc' }]).map((i) => i.row.symbol)).toEqual(['C', 'B', 'A', 'D'])
    expect(sortByRules(tied, [{ key: 'score', dir: 'asc' }]).map((i) => i.row.symbol)).toEqual(['A', 'B', 'D', 'C'])
  })
  it('filters by symbol words as well as names', () => {
    expect(filterRanked(rank(MOCK_SCREEN), { verdict: 'all', minFall: 20, maxFall: 100, steadyOnly: false, industry: '', size: '', index: '', search: 'vedl' })).toHaveLength(1)
    expect(filterRanked(rank(MOCK_SCREEN), { verdict: 'all', minFall: 20, maxFall: 100, steadyOnly: false, industry: '', size: 'mid', index: '', search: '' }).map((i) => i.row.symbol)).toEqual(['KPITTECH', 'PIIND'])
    const all = { verdict: 'all' as const, minFall: 20, maxFall: 100, steadyOnly: false, industry: '', size: '' as const, search: '' }
    expect(filterRanked(rank(MOCK_SCREEN), { ...all, index: 'Nifty IT' }, new Set(['KPITTECH'])).map((i) => i.row.symbol)).toEqual(['KPITTECH'])
    expect(filterRanked(rank(MOCK_SCREEN), { ...all, index: 'Nifty IT' })).toEqual([])
    expect(filterRanked(rank(MOCK_SCREEN), { verdict: 'all', minFall: 56, maxFall: 59, steadyOnly: false, industry: '', size: '', index: '', search: '' }).map((i) => i.row.symbol)).toEqual(['KPITTECH', 'SWIGGY'])
  })
  it('builds a basket of at most ten Buys, two per industry', () => {
    const many = Array.from({ length: 14 }, (_, i) => item({ symbol: `S${i}`, industry: `I${Math.floor(i / 3)}` }, 99 - i))
    const basket = basketOf([...many, { ...item({ symbol: 'W' }), verdict: 'watch' }])
    expect(basket).toHaveLength(10)
    expect(basket.map((i) => i.row.symbol)).toEqual(['S0', 'S1', 'S3', 'S4', 'S6', 'S7', 'S9', 'S10', 'S12', 'S13'])
  })
})

describe('plan, meter and track record', () => {
  it('splits 5% of the capital into thirds at the price, 10% lower and 20% lower', () => {
    const plan = planOf(100, 1_000_000)
    expect(plan.total).toBe(50_000)
    expect(plan.steps.map((s) => [s.dropPct, s.price])).toEqual([[0, 100], [10, 90], [20, 80]])
    expect(plan.average).toBeCloseTo(89.26, 2)
    expect(plan.sellAt).toBeCloseTo(116.03, 2)
  })
  it('places Nifty between its high and the buy line, or gives nothing without history', () => {
    const meter = meterOf({ ...MOCK_SCREEN, marketBelowPct: 25 })!
    expect(meter.share).toBe(1)
    expect(meter.buyAt / meter.high).toBeCloseTo(0.85)
    expect(meterOf({ ...MOCK_SCREEN, marketSeries: [] })).toBeUndefined()
  })
  it('sums up past Buys that have a full year behind them', () => {
    const record = trackRecordOf([
      signal({ day: '2020-03-23', end12m: 10, worst12m: -25, best: [1, 2, 3, 15] }),
      signal({ day: '2020-03-24', end12m: 30, worst12m: -5, best: [1, 2, 3, 40] }),
      signal({ day: '2022-06-01', end12m: 50, worst12m: -1, best: [1, 2, 3, 60] }),
      signal({ day: '2022-06-02', end12m: 70, worst12m: -2, best: [1, 2, 3, 80] }),
      signal({ day: '2026-10-01', end12m: null, worst12m: null, best: [1, null, null, null] }),
      signal({ steady: false }),
      signal({ day: '2026-09-01', end12m: null, worst12m: -3, best: [1, 2, 3, 10] }),
      signal({ day: '2026-09-02', end12m: 5, worst12m: null, best: [1, 2, 3, 10] }),
    ])
    expect(record).toEqual({ buys: 7, falls: 3, known: 4, rose20Pct: 75, medianYearPct: 40, fellFurtherPct: 25, worstYearPct: 10 })
    expect(trackRecordOf([signal({ steady: false })])).toBeUndefined()
    expect(trackRecordOf([signal({ end12m: 5 }), signal({ end12m: 9 }), signal({ end12m: 7 })])?.medianYearPct).toBe(7)
  })
})
