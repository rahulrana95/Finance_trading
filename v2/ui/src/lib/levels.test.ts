import { describe, expect, it } from 'vitest'
import type { DayClose } from '../api/types'
import { busiestBand, levelsOf, turnOf, turningPoints, zones } from './levels'

const day = (i: number) => new Date(Date.UTC(2025, 0, 1 + i)).toISOString().slice(0, 10)
const series = (closes: number[], volume = (_: number) => 1000): DayClose[] => closes.map((close, i) => ({ day: day(i), close, volume: volume(i) }))
/** A saw: lows at 90 and 100 and highs at 120 and 130, then today at 110. */
const saw = (): DayClose[] => {
  const legs = [100, 120, 90, 130, 100.5, 120.5, 110]
  const out: number[] = []
  for (let k = 0; k < legs.length - 1; k++) for (let j = 0; j < 15; j++) out.push((legs[k] as number) + (((legs[k + 1] as number) - (legs[k] as number)) * j) / 15)
  out.push(110)
  return series(out)
}

describe('support and resistance', () => {
  it('finds turning points either side of a window', () => {
    const s = saw()
    expect(turningPoints(s, 'low').map((p) => Math.round(p.close))).toEqual([90, 101])
    expect(turningPoints(s, 'high').map((p) => Math.round(p.close))).toEqual([120, 130, 121])
  })
  it('groups nearby turning points into zones, nearest first, and keeps sides apart', () => {
    const pts = [{ day: '2025-01-01', close: 100 }, { day: '2025-03-01', close: 102 }, { day: '2025-02-01', close: 90 }, { day: '2025-04-01', close: 130 }]
    const below = zones(pts, 110, 'below')
    expect(below.map((z) => [Math.round(z.price), z.touches, z.lastDay])).toEqual([[101, 2, '2025-03-01'], [90, 1, '2025-02-01']])
    expect(below[0]?.distancePct).toBeCloseTo(-8.2, 1)
    expect(zones(pts, 110, 'above').map((z) => z.price)).toEqual([130])
  })
  it('finds the busiest price band, or nothing without volume', () => {
    const s = series([10, 10, 20, 30], (i) => (i < 2 ? 500 : 100))
    const b = busiestBand(s)
    expect(b?.from).toBe(10)
    expect(b?.sharePct).toBeCloseTo(83.3, 1)
    expect(busiestBand(series([10, 10], () => 0))).toBeNull()
    expect(busiestBand([{ day: '2025-01-01', close: 5 }, { day: '2025-01-02', close: 5, volume: 10 }])?.sharePct).toBe(100)
  })
  it('puts it together, and needs enough days', () => {
    const l = levelsOf(saw())
    expect(l?.supports.map((z) => Math.round(z.price))).toEqual([101, 90])
    expect(l?.resistances.map((z) => [Math.round(z.price), z.touches])).toEqual([[120, 2], [130, 1]])
    expect([l?.low.close, l?.high.close]).toEqual([90, 130])
    expect(levelsOf(series([1, 2, 3]))).toBeNull()
    expect(levelsOf([])).toBeNull()
  })
})

describe('is it turning', () => {
  it('measures the distance from the low, the 20-day average and recent volume', () => {
    const closes = Array.from({ length: 80 }, (_, i) => (i < 60 ? 100 - i : 40 + (i - 60)))
    const t = turnOf(series(closes, (i) => (i >= 75 ? 3000 : 1000)))
    expect(t?.low.close).toBe(40)
    expect(t?.abovePct).toBeCloseTo(47.5, 1)
    expect(t?.daysSinceLow).toBe(19)
    expect(t?.aboveShortAvg).toBe(true)
    expect(t?.volumeTimes).toBeCloseTo(3, 5)
  })
  it('says when it is at its low, with volume unknown, and needs enough days', () => {
    const falling = Array.from({ length: 60 }, (_, i) => ({ day: day(i), close: 100 - i }))
    const t = turnOf(falling)
    expect([t?.daysSinceLow, t?.aboveShortAvg, t?.volumeTimes]).toEqual([0, false, null])
    expect(turnOf(falling.slice(0, 10))).toBeNull()
  })
})
