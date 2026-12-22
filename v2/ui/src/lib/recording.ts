// Turns chart bars and indicator results into recorded periods, and analyses saved ones.
// Plain functions, so every number can be tested without drawing a chart.
import type { Bar, IndicatorSetting, RecordedPeriod } from '../api/types'
import { PRICE_COLUMNS } from '../constants'

/** One indicator's values, aligned with the bars: each item maps figure key -> value. */
export type IndicatorResult = Record<string, number | undefined | null>[]

export const columnName = (s: IndicatorSetting, figure: string): string => `${s.name}(${s.params.join(',')}).${figure}`

export function columnsFor(settings: IndicatorSetting[]): string[] {
  return [...PRICE_COLUMNS, ...settings.flatMap((s) => s.figures.map((f) => columnName(s, f)))]
}

const clean = (value: number | null | undefined): number | null =>
  value === null || value === undefined || !Number.isFinite(value) ? null : Math.round(value * 10_000) / 10_000

/** Rows for each period: the bar's time and prices, then every figure of every indicator. */
export function record(bars: Bar[], settings: IndicatorSetting[], results: Record<string, IndicatorResult>, periods: { start: number; end: number }[]): RecordedPeriod[] {
  return periods.map(({ start, end }) => {
    const [from, to] = start <= end ? [start, end] : [end, start]
    const rows: (number | null)[][] = []
    bars.forEach((b, i) => {
      if (b.t < from || b.t > to) return
      const values = settings.flatMap((s) => s.figures.map((f) => clean(results[s.name]?.[i]?.[f])))
      rows.push([b.t, b.o, b.h, b.l, b.c, b.v, ...values])
    })
    return { start: from, end: to, rows }
  })
}

const csvCell = (v: string | number | null): string => (v === null ? '' : typeof v === 'number' ? String(v) : /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v)

/** One CSV: a period number first, the time as text, then the recorded columns. */
export function toCsv(columns: string[], periods: RecordedPeriod[]): string {
  const head = ['period', 'date', ...columns]
  const lines = periods.flatMap((p, n) => p.rows.map((row) => [n + 1, new Date(row[0] ?? 0).toISOString(), ...row].map(csvCell).join(',')))
  return [head.map(csvCell).join(','), ...lines].join('\n')
}

export interface ColumnStats {
  first: number | null
  last: number | null
  change: number | null
  min: number | null
  max: number | null
  mean: number | null
  /** Times the value went from below 0 to 0 or above, and from 0 or above to below 0. */
  crossUp: number
  crossDown: number
  /** Share of steps where it rose. */
  rising: number | null
}

export function stats(values: (number | null)[]): ColumnStats {
  const xs = values.filter((v): v is number => v !== null)
  let crossUp = 0
  let crossDown = 0
  let ups = 0
  for (let i = 1; i < xs.length; i++) {
    const [a, b] = [xs[i - 1]!, xs[i]!]
    if (a < 0 && b >= 0) crossUp++
    if (a >= 0 && b < 0) crossDown++
    if (b > a) ups++
  }
  const first = xs[0] ?? null
  const last = xs[xs.length - 1] ?? null
  return {
    first,
    last,
    change: first !== null && last !== null ? last - first : null,
    min: xs.length ? Math.min(...xs) : null,
    max: xs.length ? Math.max(...xs) : null,
    mean: xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null,
    crossUp,
    crossDown,
    rising: xs.length > 1 ? ups / (xs.length - 1) : null,
  }
}

export const columnValues = (period: RecordedPeriod, index: number): (number | null)[] => period.rows.map((r) => r[index] ?? null)

export interface PeriodSummary {
  start: number
  end: number
  bars: number
  /** Close-to-close move over the period, in percent. */
  movePct: number | null
  /** Deepest fall from a high inside the period, in percent (negative). */
  worstPct: number | null
}

export function periodSummary(period: RecordedPeriod): PeriodSummary {
  const closes = columnValues(period, PRICE_COLUMNS.indexOf('close')).filter((v): v is number => v !== null)
  let peak = -Infinity
  let worst = 0
  for (const c of closes) {
    peak = Math.max(peak, c)
    worst = Math.min(worst, (c / peak - 1) * 100)
  }
  return {
    start: period.start,
    end: period.end,
    bars: period.rows.length,
    movePct: closes.length > 1 ? (closes[closes.length - 1]! / closes[0]! - 1) * 100 : null,
    worstPct: closes.length ? worst : null,
  }
}

/** The same column across all periods: one stats row per period, plus their average. */
export function compare(periods: RecordedPeriod[], index: number): { rows: ColumnStats[]; average: Partial<Record<keyof ColumnStats, number | null>> } {
  const rows = periods.map((p) => stats(columnValues(p, index)))
  const keys: (keyof ColumnStats)[] = ['first', 'last', 'change', 'min', 'max', 'mean', 'crossUp', 'crossDown', 'rising']
  const average = Object.fromEntries(
    keys.map((k) => {
      const xs = rows.map((r) => r[k]).filter((v): v is number => v !== null)
      return [k, xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null]
    }),
  )
  return { rows, average }
}

export const formatNumber = (v: number | null | undefined, digits = 2): string =>
  v === null || v === undefined ? '–' : v.toLocaleString('en-IN', { maximumFractionDigits: digits, minimumFractionDigits: 0 })

export function barTime(t: number, interval: string): string {
  const d = new Date(t)
  const date = d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'Asia/Kolkata' })
  if (interval === '1d' || interval === '1wk') return date
  return `${date} ${d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Asia/Kolkata' })}`
}
