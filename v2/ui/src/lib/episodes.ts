// Pure helpers for a stock's chart: its past falls and recoveries, and how it moves with Nifty.
import type { DayClose } from '../api/types'
import { MOVE_YEARS, NIFTY_FALL_PCT, RECOVERY_FALL_PCT } from '../constants'
import { addDays } from './signals'

const YEAR_DAYS = 252
const WEEK_DAYS = 5
const MONTH_DAYS = 21

export interface Episode {
  /** The day of the 1-year high it fell from. */
  peak: string
  low: string
  /** First day back at or above that high; null while it is not back. */
  back: string | null
  depthPct: number
  /** Trading months from the low to the day it got back. */
  lowToBackMonths: number | null
}

/**
 * Every fall of `minPct`% or more from the 1-year high, until the stock closed at that high again.
 * A new fall can start only after the last one recovered.
 */
export function episodes(closes: DayClose[], minPct: number = RECOVERY_FALL_PCT): Episode[] {
  const out: Episode[] = []
  let t = 0
  while (t < closes.length) {
    const from = Math.max(0, t - YEAR_DAYS + 1)
    let peak = from
    for (let k = from; k <= t; k++) if ((closes[k] as DayClose).close >= (closes[peak] as DayClose).close) peak = k
    const high = (closes[peak] as DayClose).close
    if ((1 - (closes[t] as DayClose).close / high) * 100 < minPct) {
      t += 1
      continue
    }
    let low = t
    let k = t + 1
    for (; k < closes.length && (closes[k] as DayClose).close < high; k++) if ((closes[k] as DayClose).close < (closes[low] as DayClose).close) low = k
    const back = k < closes.length ? k : null
    out.push({
      peak: (closes[peak] as DayClose).day,
      low: (closes[low] as DayClose).day,
      back: back === null ? null : (closes[back] as DayClose).day,
      depthPct: (1 - (closes[low] as DayClose).close / high) * 100,
      lowToBackMonths: back === null ? null : Math.round(((back - low) / MONTH_DAYS) * 10) / 10,
    })
    t = back === null ? closes.length : back + 1
  }
  return out
}

/** The close on `day`, or on the last trading day before it (the first close when it is earlier). */
export function closeOn(closes: DayClose[], day: string): number {
  let lo = 0
  let hi = closes.length - 1
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1
    if ((closes[mid] as DayClose).day <= day) lo = mid
    else hi = mid - 1
  }
  return (closes[lo] as DayClose).close
}

export interface MarketFall {
  from: string
  to: string
  niftyPct: number
  stockPct: number
}

export interface Move {
  /** How closely weekly moves line up: the correlation, 0-1. */
  match: number
  /** How big its swings are against Nifty's (beta). */
  swing: number
  /** Average move in a week Nifty fell 1%, and in a week it rose 1%. */
  onDown: number
  onUp: number
  falls: MarketFall[]
}

const mean = (xs: number[]): number => xs.reduce((s, x) => s + x, 0) / xs.length

/** Weekly moves of the stock against Nifty over the last 3 years, and what it did in every Nifty fall of 10%+. */
export function moveWithNifty(stock: DayClose[], nifty: DayClose[]): Move | undefined {
  const last = stock[stock.length - 1]
  if (!last || !nifty.length) return undefined
  const since = addDays(last.day, -Math.round(365.25 * MOVE_YEARS))
  const recent = stock.filter((c) => c.day >= since)
  const weeks = recent.filter((_, i) => (recent.length - 1 - i) % WEEK_DAYS === 0)
  const pairs = weeks.slice(1).map((w, i) => {
    const prev = weeks[i] as DayClose
    return [w.close / prev.close - 1, closeOn(nifty, w.day) / closeOn(nifty, prev.day) - 1] as const
  })
  const down = pairs.filter(([, n]) => n < 0)
  const up = pairs.filter(([, n]) => n > 0)
  if (!down.length || !up.length) return undefined
  const ms = mean(pairs.map(([s]) => s))
  const mn = mean(pairs.map(([, n]) => n))
  const cov = mean(pairs.map(([s, n]) => (s - ms) * (n - mn)))
  const varN = mean(pairs.map(([, n]) => (n - mn) ** 2))
  const varS = mean(pairs.map(([s]) => (s - ms) ** 2))
  const capture = (set: (readonly [number, number])[]) => mean(set.map(([s]) => s)) / mean(set.map(([, n]) => n))
  const start = (stock[0] as DayClose).day
  const falls = episodes(nifty.filter((c) => c.day >= start), NIFTY_FALL_PCT).map((e) => ({
    from: e.peak,
    to: e.low,
    niftyPct: (closeOn(nifty, e.low) / closeOn(nifty, e.peak) - 1) * 100,
    stockPct: (closeOn(stock, e.low) / closeOn(stock, e.peak) - 1) * 100,
  }))
  return { match: varS ? cov / Math.sqrt(varN * varS) : 0, swing: cov / varN, onDown: capture(down), onUp: capture(up), falls }
}

/** Plain words for the match. */
export const matchWord = (match: number): string => (match >= 0.6 ? 'closely' : match >= 0.4 ? 'partly' : 'loosely')
