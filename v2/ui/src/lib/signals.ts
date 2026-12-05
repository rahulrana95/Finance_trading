// Pure helpers for the past-signals card and its charts.
import type { MarketPoint, Signal } from '../api/types'
import { DEEP_FALL_PCT } from '../constants'

export interface Span {
  from: number
  to: number
}

/** Runs of consecutive points where the market was in a deep fall, as index ranges. */
export function deepSpans(series: MarketPoint[], threshold: number = DEEP_FALL_PCT): Span[] {
  const spans: Span[] = []
  series.forEach((p, i) => {
    if (p.belowPct < threshold) return
    const last = spans[spans.length - 1]
    if (last && last.to === i - 1) last.to = i
    else spans.push({ from: i, to: i })
  })
  return spans
}

/** Index of the last point on or before `day` (0 when the day is before the series). */
export function pointIndex(series: MarketPoint[], day: string): number {
  let found = 0
  series.forEach((p, i) => {
    if (p.day <= day) found = i
  })
  return found
}

export const addDays = (day: string, days: number): string => {
  const d = new Date(`${day}T00:00:00Z`)
  d.setUTCDate(d.getUTCDate() + days)
  return d.toISOString().slice(0, 10)
}

export interface PeriodCount {
  label: string
  signals: number
  falls: number
  rose20: number
  known: number
}

const SAME_FALL_DAYS = 90

/** Separate market falls: signal days more than three months apart start a new fall. */
export function separateFalls(days: string[]): number {
  const sorted = [...new Set(days)].sort()
  return sorted.filter((d, i) => i === 0 || addDays(sorted[i - 1] as string, SAME_FALL_DAYS) < d).length
}

/** Signals since a date: how many, in how many separate market falls, and how many rose 20% within a year. */
export function countSince(signals: Signal[], since: string, label: string): PeriodCount {
  const picked = signals.filter((s) => s.day >= since)
  const year = picked.filter((s) => s.best[3] !== null && s.best[3] !== undefined)
  return { label, signals: picked.length, falls: separateFalls(picked.map((s) => s.day)), rose20: year.filter((s) => (s.best[3] as number) >= 20).length, known: year.length }
}

/** A rise for a table cell: "+35%", or a dash where that time has not passed yet. */
export const rise = (value: number | null | undefined): string => (value === null || value === undefined ? '–' : `${value >= 0 ? '+' : ''}${value.toFixed(0)}%`)
