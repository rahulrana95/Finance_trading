import { describe, expect, it } from 'vitest'
import type { Bar, IndicatorSetting } from '../api/types'
import { barTime, columnName, columnsFor, columnValues, compare, formatNumber, periodSummary, record, stats, toCsv } from './recording'

const bar = (t: number, c: number): Bar => ({ t, o: c, h: c + 1, l: c - 1, c, v: 10 })
const macd: IndicatorSetting = { name: 'MACD', params: [12, 26, 9], figures: ['dif', 'macd'] }

describe('columns', () => {
  it('names each figure with its settings, after the prices', () => {
    expect(columnName(macd, 'dif')).toBe('MACD(12,26,9).dif')
    expect(columnsFor([macd])).toEqual(['time', 'open', 'high', 'low', 'close', 'volume', 'MACD(12,26,9).dif', 'MACD(12,26,9).macd'])
    expect(columnsFor([])).toHaveLength(6)
  })
})

describe('record', () => {
  const bars = [bar(1, 100), bar(2, 101), bar(3, 102), bar(4, 103)]
  const results = { MACD: [{ dif: -1 }, { dif: 0.123456, macd: Number.NaN }, { dif: null }, {}] }
  it('keeps the bars inside each period, with every value, cleaned and rounded', () => {
    const [p] = record(bars, [macd], results, [{ start: 2, end: 3 }])
    expect(p).toEqual({ start: 2, end: 3, rows: [[2, 101, 102, 100, 101, 10, 0.1235, null], [3, 102, 103, 101, 102, 10, null, null]] })
  })
  it('accepts a period picked right to left, and an indicator with no values yet', () => {
    const [p] = record(bars, [macd, { name: 'RSI', params: [14], figures: ['rsi1'] }], results, [{ start: 4, end: 4 }, { start: 9, end: 1 }].slice(1))
    expect([p!.start, p!.end, p!.rows.length]).toEqual([1, 9, 4])
    expect(p!.rows[0]!.slice(6)).toEqual([-1, null, null])
  })
})

describe('toCsv', () => {
  it('writes a header, a period number and a readable time; quotes text that needs it', () => {
    const csv = toCsv(['time', 'a,b', 'say "hi"'], [{ start: 0, end: 0, rows: [[0, 1.5, null]] }, { start: 0, end: 0, rows: [[]] }])
    expect(csv.split('\n')).toEqual(['period,date,time,"a,b","say ""hi"""', '1,1970-01-01T00:00:00.000Z,0,1.5,', '2,1970-01-01T00:00:00.000Z'])
  })
})

describe('stats', () => {
  it('counts crossings through 0 and how often it rose, skipping gaps', () => {
    const s = stats([-2, null, -1, 1, 2, -3, 0])
    expect(s).toEqual({ first: -2, last: 0, change: 2, min: -3, max: 2, mean: -0.5, crossUp: 2, crossDown: 1, rising: 4 / 5 })
  })
  it('has nothing to say about an empty or single value', () => {
    expect(stats([null])).toEqual({ first: null, last: null, change: null, min: null, max: null, mean: null, crossUp: 0, crossDown: 0, rising: null })
    expect(stats([5]).rising).toBeNull()
  })
})

describe('periods', () => {
  const p = { start: 1, end: 3, rows: [[1, 0, 0, 0, 100, 0], [2, 0, 0, 0, 110, 0], [3, 0, 0, 0, 99, 0]] }
  it('reads one column', () => expect(columnValues(p, 4)).toEqual([100, 110, 99]))
  it('reads a missing cell as no value', () => expect(columnValues({ start: 0, end: 0, rows: [[1]] }, 4)).toEqual([null]))
  it('sums up the move and the worst dip from a high', () => {
    const s = periodSummary(p)
    expect(s.bars).toBe(3)
    expect(s.movePct).toBeCloseTo(-1)
    expect(s.worstPct).toBeCloseTo(-10)
  })
  it('has no move without two closes', () => {
    expect(periodSummary({ start: 0, end: 0, rows: [] })).toMatchObject({ movePct: null, worstPct: null })
    expect(periodSummary({ start: 0, end: 0, rows: [[1, 0, 0, 0, 5, 0]] })).toMatchObject({ movePct: null, worstPct: 0 })
  })
  it('compares one column across periods and averages what it can', () => {
    const empty = { start: 0, end: 0, rows: [] }
    const { rows, average } = compare([p, empty], 4)
    expect(rows[1]!.first).toBeNull()
    expect(average.first).toBe(100)
    expect(average.crossUp).toBe(0)
    expect(compare([empty], 4).average.first).toBeNull()
  })
})

describe('formatting', () => {
  it('shows a dash for no value', () => {
    expect(formatNumber(null)).toBe('–')
    expect(formatNumber(undefined)).toBe('–')
    expect(formatNumber(1234.5678)).toBe('1,234.57')
  })
  it('shows the date for day bars and the time too for shorter ones, in India time', () => {
    const t = Date.UTC(2026, 11, 4, 4, 0)
    expect(barTime(t, '1d')).toBe('4 Dec 2026')
    expect(barTime(t, '1wk')).toBe('4 Dec 2026')
    expect(barTime(t, '5m')).toBe('4 Dec 2026 09:30')
  })
})
