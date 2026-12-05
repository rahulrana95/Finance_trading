// Shapes shared by the interface and the server (camelCase, as the server sends them).

export type MarketState = 'deep' | 'down' | 'fine'
export type Confidence = 'high' | 'medium' | 'low'

export interface Chance {
  targetPct: number
  months: number
  hits: number
  total: number
  pct: number
  low: number
  high: number
}

/** Falls in the last `years` years and how they recovered (months to get back to the old high). */
export interface Recovery {
  years: number
  times: number
  back: number
  avgMonths: number | null
  fastestMonths: number | null
  slowestMonths: number | null
  rose20Pct: number | null
  withYear: number
}

export interface Odds {
  level: number
  market: MarketState
  steadyOnly: boolean
  events: number
  eventsWithYear: number
  higherAfter12mPct: number
  fellFurtherPct: number
  chances: Chance[]
  recovery: Recovery[]
}

export interface Signal {
  symbol: string
  name: string
  day: string
  price: number
  belowPct: number
  marketBelowPct: number
  steady: boolean
  /** Largest rise within 1, 3, 6 and 12 months; null where that time has not passed. */
  best: Array<number | null>
  end12m: number | null
  worst12m: number | null
}

export interface MarketPoint {
  day: string
  close: number
  belowPct: number
}

export interface DayClose {
  day: string
  close: number
  /** Shares traded that day; 0 or missing when unknown. */
  volume?: number
}

export interface Evidence {
  label: string
  met: boolean
  detail: string
}

export interface Quality {
  passes: boolean
  years: string
  revenueGrowthPct: number | null
  profitGrowthPct: number | null
  reasons: string[]
}

export type Size = 'large' | 'mid' | 'small' | ''
export type Cause = 'sector' | 'earnings' | 'shock' | 'valuation' | ''

/** A large one-day fall since the high, and its volume against the 50 days before. */
export interface Drop {
  day: string
  pct: number
  volumeTimes: number | null
}

/** Why it fell, from public numbers: against Nifty, its industry, its results and its biggest drops. */
export interface FallWhy {
  peakDay: string
  peakPrice: number
  niftyPct: number | null
  sectorPct: number | null
  sectorPeers: number
  quarter: string
  revenueYoyPct: number | null
  profitYoyPct: number | null
  drops: Drop[]
  cause: Cause
}

export interface ScreenRow {
  symbol: string
  name: string
  industry: string
  lastPrice: number
  priceAsOf: string
  yearHigh: number
  belowPct: number
  level: number
  ownFalls: number
  ownHigherAfterYear: number
  ownFallsWithYear: number
  ownRecovery: Recovery[]
  worstDayPct: number
  quality: Quality
  confidence: Confidence
  evidence: Evidence[]
  /** Rupees; null when the share count is unknown. */
  marketCap: number | null
  size: Size
  /** Average rupees traded a day over the last month. */
  tradedValue: number
  /** Average shares traded a day over the last month. */
  volume: number
  why: FallWhy
}

export interface Screen {
  id: string
  createdAt: string
  universe: number
  priced: number
  marketBelowPct: number
  market: MarketState
  odds: Odds[]
  rows: ScreenRow[]
  signals: Signal[]
  marketSeries: MarketPoint[]
}

export interface ScreenState {
  running: boolean
  error: string | null
  screen: Screen | null
}

export interface Session {
  email: string
}

/** One NSE index and its members (official list from the NSE archive). */
export interface IndexMember {
  symbol: string
  company: string
  industry: string
  isin: string
  /** F&O lot size; only on the F&O list. */
  lot?: number | null
}
export interface IndexList {
  name: string
  group: string
  fetchedAt: string
  members: IndexMember[]
}

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly code: string,
  ) {
    super(message)
  }
}

export interface Api {
  signIn(email: string, password: string): Promise<Session>
  getScreen(): Promise<ScreenState>
  startScreen(): Promise<ScreenState>
  getPrices(symbol: string, start?: string, end?: string): Promise<DayClose[]>
  getIndices(): Promise<IndexList[]>
}
