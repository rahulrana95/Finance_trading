// Pure helpers that turn a scan into calls: Buy, Watch or Avoid, a score, a plan and a basket.
import type { Screen, ScreenRow, Signal, Size } from '../api/types'
import {
  BASKET_PER_INDUSTRY,
  BASKET_SIZE,
  BUY_LEVEL_PCT,
  DEEP_FALL_PCT,
  KEY_TARGET_PCT,
  PLAN_CAPITAL,
  PLAN_SELL_PCT,
  PLAN_SLICE,
  PLAN_STEPS,
  VERDICT_RANK,
  WATCH_MARKET_PCT,
  type Verdict,
} from '../constants'
import { cellOf, rowOdds } from './screen'
import { separateFalls } from './signals'

/** Buy is the high-confidence case; Watch is a steady business down 25%+ waiting for the market. */
export function verdictOf(row: ScreenRow): Verdict {
  if (row.confidence === 'high') return 'buy'
  return row.quality.passes && row.level >= BUY_LEVEL_PCT ? 'watch' : 'avoid'
}

export interface Score {
  /** Share of similar past falls that rose 20% within a year, 0-100. */
  pct: number
  low: number
  high: number
  events: number
}

export function scoreOf(screen: Screen, row: ScreenRow): Score {
  const odds = rowOdds(screen, row)
  const cell = cellOf(odds, KEY_TARGET_PCT, 12)
  return { pct: Math.round(cell?.pct ?? 0), low: Math.round(cell?.low ?? 0), high: Math.round(cell?.high ?? 0), events: odds?.events ?? 0 }
}

/** The short reasons shown on a row. */
export function reasonsOf(screen: Screen, row: ScreenRow): string[] {
  const market = screen.market === 'deep' ? 'Market in a deep fall' : screen.market === 'down' ? 'Market in a fall, not deep' : 'Market not in a fall'
  const business = row.quality.passes ? 'Steady, growing business' : (row.quality.reasons[0] ?? 'Business not steady')
  return [market, business, `Fell ${row.belowPct.toFixed(0)}% from its 1-year high`]
}

export type SortKey = 'best' | 'score' | 'below' | 'name' | 'price' | 'cap' | 'size' | 'traded'
export type SortDir = 'asc' | 'desc'
/** One step of a sort: the column and its direction. Several steps sort in priority order. */
export interface SortRule {
  key: SortKey
  dir: SortDir
}
const SIZE_RANK: Record<Size, number> = { large: 3, mid: 2, small: 1, '': 0 }
export interface Ranked {
  row: ScreenRow
  verdict: Verdict
  score: Score
}

export const rank = (screen: Screen): Ranked[] => screen.rows.map((row) => ({ row, verdict: verdictOf(row), score: scoreOf(screen, row) }))

/** What each column sorts by. "Best" is the verdict, then the score, then the depth of the fall. */
export function sortValue(item: Ranked, key: SortKey): number | string {
  const { row, verdict, score } = item
  const values: Record<SortKey, number | string> = {
    best: VERDICT_RANK[verdict] * 1e6 + score.pct * 1e3 + row.belowPct,
    score: score.pct,
    below: row.belowPct,
    name: row.name,
    price: row.lastPrice,
    cap: row.marketCap ?? -1,
    size: SIZE_RANK[row.size],
    traded: row.tradedValue,
  }
  return values[key]
}

/** Names start A to Z; numbers start largest first. */
export const firstDir = (key: SortKey): SortDir => (key === 'name' ? 'asc' : 'desc')

function compare(a: Ranked, b: Ranked, { key, dir }: SortRule): number {
  const x = sortValue(a, key)
  const y = sortValue(b, key)
  return (dir === 'asc' ? 1 : -1) * (typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y)))
}

/** Sort by the first rule; where two stocks tie, by the next rule, and so on. */
export function sortByRules(items: Ranked[], rules: SortRule[]): Ranked[] {
  return [...items].sort((a, b) => {
    for (const rule of rules) {
      const order = compare(a, b, rule)
      if (order) return order
    }
    return 0
  })
}

export const sortRanked = (items: Ranked[], key: SortKey, dir: SortDir = firstDir(key)): Ranked[] => sortByRules(items, [{ key, dir }])

export interface Filters {
  verdict: Verdict | 'all'
  /** Keep stocks whose fall from the 1-year high is within this range, in %. */
  minFall: number
  maxFall: number
  steadyOnly: boolean
  industry: string
  size: Size
  /** Only members of this NSE index; '' for any. */
  index: string
  search: string
}

/** `members` is the member list of the chosen index (empty when none is chosen or it is unknown). */
export function filterRanked(items: Ranked[], f: Filters, members: ReadonlySet<string> = new Set()): Ranked[] {
  const words = f.search.trim().toLowerCase()
  return items.filter(
    ({ row, verdict }) =>
      (f.verdict === 'all' || verdict === f.verdict) &&
      row.belowPct >= f.minFall &&
      row.belowPct <= f.maxFall &&
      (!f.steadyOnly || row.quality.passes) &&
      (!f.industry || row.industry === f.industry) &&
      (!f.size || row.size === f.size) &&
      (!f.index || members.has(row.symbol)) &&
      (!words || `${row.name} ${row.symbol}`.toLowerCase().includes(words)),
  )
}

/** The best Buys, at most two per industry so one sector cannot sink the basket. */
export function basketOf(items: Ranked[]): Ranked[] {
  const per = new Map<string, number>()
  const out: Ranked[] = []
  for (const item of sortRanked(items.filter((i) => i.verdict === 'buy'), 'best')) {
    const taken = per.get(item.row.industry) ?? 0
    if (taken >= BASKET_PER_INDUSTRY || out.length === BASKET_SIZE) continue
    per.set(item.row.industry, taken + 1)
    out.push(item)
  }
  return out
}

export interface PlanStep {
  dropPct: number
  price: number
  amount: number
}
export interface Plan {
  total: number
  steps: PlanStep[]
  /** Average price if every step fills. */
  average: number
  sellAt: number
}

/** Up to 5% of capital, bought in thirds: now, 10% lower and 20% lower; sell at +30%. */
export function planOf(lastPrice: number, capital: number = PLAN_CAPITAL): Plan {
  const total = capital * PLAN_SLICE
  const amount = total / PLAN_STEPS.length
  const steps = PLAN_STEPS.map((dropPct) => ({ dropPct, price: lastPrice * (1 - dropPct / 100), amount }))
  const average = steps.length / steps.reduce((sum, s) => sum + 1 / s.price, 0)
  return { total, steps, average, sellAt: average * (1 + PLAN_SELL_PCT / 100) }
}

export interface Meter {
  close: number
  high: number
  watchAt: number
  buyAt: number
  /** How far along the bar today's fall is, 0-1 (full at 20%). */
  share: number
}

/** Where Nifty sits between its 1-year high and the deep-fall line. */
export function meterOf(screen: Screen): Meter | undefined {
  const last = screen.marketSeries[screen.marketSeries.length - 1]
  if (!last) return undefined
  const high = last.close / (1 - screen.marketBelowPct / 100)
  return {
    close: last.close,
    high,
    watchAt: high * (1 - WATCH_MARKET_PCT / 100),
    buyAt: high * (1 - DEEP_FALL_PCT / 100),
    share: Math.min(screen.marketBelowPct / 20, 1),
  }
}

export interface TrackRecord {
  buys: number
  falls: number
  known: number
  rose20Pct: number
  medianYearPct: number
  fellFurtherPct: number
  worstYearPct: number
}

const median = (values: number[]): number => {
  const s = [...values].sort((a, b) => a - b)
  const mid = Math.floor(s.length / 2)
  return s.length % 2 ? (s[mid] as number) : ((s[mid - 1] as number) + (s[mid] as number)) / 2
}

/** How every past Buy signal turned out: steady businesses only, with a full year behind them. */
export function trackRecordOf(signals: Signal[]): TrackRecord | undefined {
  const buys = signals.filter((s) => s.steady)
  const year = buys.filter((s) => s.best[3] != null && s.end12m != null && s.worst12m != null)
  if (!year.length) return undefined
  const share = (n: number) => Math.round((100 * n) / year.length)
  return {
    buys: buys.length,
    falls: separateFalls(buys.map((s) => s.day)),
    known: year.length,
    rose20Pct: share(year.filter((s) => (s.best[3] as number) >= KEY_TARGET_PCT).length),
    medianYearPct: median(year.map((s) => s.end12m as number)),
    fellFurtherPct: share(year.filter((s) => (s.worst12m as number) <= -KEY_TARGET_PCT).length),
    worstYearPct: Math.min(...year.map((s) => s.end12m as number)),
  }
}
