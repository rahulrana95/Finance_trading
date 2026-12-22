// Support and resistance zones and "is it turning" facts from daily closes. Pure functions.
import type { DayClose } from '../api/types'
import { LEVEL_LOOKBACK_DAYS, MAX_ZONES, NORMAL_VOLUME_DAYS, RECENT_VOLUME_DAYS, SHORT_AVG_DAYS, SWING_DAYS, VOLUME_BINS, ZONE_PCT } from '../constants'

export interface Zone {
  /** Average price of the turning points in the zone. */
  price: number
  /** How many times the price turned here. */
  touches: number
  /** The latest day it turned here. */
  lastDay: string
  /** Distance from today's price, in % (negative below, positive above). */
  distancePct: number
}

export interface Levels {
  supports: Zone[]
  resistances: Zone[]
  /** The lowest and highest close in the window. */
  low: DayClose
  high: DayClose
  /** The price band where the most shares traded over the window, if volume is known. */
  busiest: { from: number; to: number; sharePct: number } | null
}

const avg = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / xs.length

/** Turning points: a close that is the lowest (or highest) within SWING_DAYS either side. */
export function turningPoints(days: DayClose[], kind: 'low' | 'high', w: number = SWING_DAYS): DayClose[] {
  const out: DayClose[] = []
  for (let i = w; i < days.length - w; i++) {
    const near = days.slice(i - w, i + w + 1).map((d) => d.close)
    const c = (days[i] as DayClose).close
    if (c === (kind === 'low' ? Math.min(...near) : Math.max(...near))) out.push(days[i] as DayClose)
  }
  return out
}

/** Groups turning points within ZONE_PCT of each other, nearest to today's price first. */
export function zones(points: DayClose[], now: number, side: 'below' | 'above'): Zone[] {
  const sorted = [...points].filter((p) => (side === 'below' ? p.close <= now : p.close > now)).sort((a, b) => a.close - b.close)
  const groups: DayClose[][] = []
  for (const p of sorted) {
    const g = groups[groups.length - 1]
    if (g && p.close <= (g[0] as DayClose).close * (1 + ZONE_PCT / 100)) g.push(p)
    else groups.push([p])
  }
  return groups
    .map((g) => {
      const price = avg(g.map((p) => p.close))
      return { price, touches: g.length, lastDay: g.map((p) => p.day).sort().pop() as string, distancePct: (price / now - 1) * 100 }
    })
    .sort((a, b) => Math.abs(a.distancePct) - Math.abs(b.distancePct))
    .slice(0, MAX_ZONES)
}

/** The price band (one of VOLUME_BINS between the low and the high) with the most shares traded. */
export function busiestBand(days: DayClose[]): Levels['busiest'] {
  const total = days.reduce((s, d) => s + (d.volume ?? 0), 0)
  if (!total) return null
  const lo = Math.min(...days.map((d) => d.close))
  const hi = Math.max(...days.map((d) => d.close))
  const width = (hi - lo) / VOLUME_BINS || 1
  const bins = new Array<number>(VOLUME_BINS).fill(0)
  for (const d of days) {
    const b = Math.min(VOLUME_BINS - 1, Math.floor((d.close - lo) / width))
    bins[b] = (bins[b] as number) + (d.volume ?? 0)
  }
  const top = bins.indexOf(Math.max(...bins))
  return { from: lo + top * width, to: lo + (top + 1) * width, sharePct: (100 * (bins[top] as number)) / total }
}

export function levelsOf(stock: DayClose[]): Levels | null {
  const days = stock.slice(-LEVEL_LOOKBACK_DAYS)
  const last = days[days.length - 1]
  if (!last || days.length <= 2 * SWING_DAYS) return null
  const byClose = [...days].sort((a, b) => a.close - b.close)
  return {
    supports: zones(turningPoints(days, 'low'), last.close, 'below'),
    resistances: zones(turningPoints(days, 'high'), last.close, 'above'),
    low: byClose[0] as DayClose,
    high: byClose[byClose.length - 1] as DayClose,
    busiest: busiestBand(days),
  }
}

export interface Turn {
  /** The lowest close in the last year and how far today is above it. */
  low: DayClose
  abovePct: number
  daysSinceLow: number
  /** Today's close against its 20-day average. */
  aboveShortAvg: boolean
  /** Average volume of the last 5 days against the 50 before; null when volume is unknown. */
  volumeTimes: number | null
}

export function turnOf(stock: DayClose[]): Turn | null {
  const year = stock.slice(-LEVEL_LOOKBACK_DAYS / 2)
  const last = year[year.length - 1]
  if (!last || year.length < NORMAL_VOLUME_DAYS + RECENT_VOLUME_DAYS) return null
  let at = 0
  year.forEach((d, i) => {
    if (d.close <= (year[at] as DayClose).close) at = i
  })
  const low = year[at] as DayClose
  const recent = year.slice(-RECENT_VOLUME_DAYS).map((d) => d.volume ?? 0)
  const normal = year.slice(-RECENT_VOLUME_DAYS - NORMAL_VOLUME_DAYS, -RECENT_VOLUME_DAYS).map((d) => d.volume ?? 0)
  return {
    low,
    abovePct: (last.close / low.close - 1) * 100,
    daysSinceLow: year.length - 1 - at,
    aboveShortAvg: last.close > avg(year.slice(-SHORT_AVG_DAYS).map((d) => d.close)),
    volumeTimes: avg(normal) > 0 ? avg(recent) / avg(normal) : null,
  }
}
