// Seed data for the mock. Prices and recovery figures are a real snapshot (daily closes to
// 17 Nov 2026 from a public source). Business figures are from the research notes in
// research/2026-11-market-moves/company_research.md; null means "not confirmed".
import type { Business, Evidence, FinYear, MarketPoint, MarketState, Odds, Quality, Screen, Settings, Signal, StockStatus } from '../types'
import snapshot from './prices.snapshot.json'

export interface SeedStock {
  symbol: string
  name: string
  industry: string
  status: StockStatus
  lotSize: number | null
  isLender: boolean
  financials: FinYear[]
  debtToEquity: number | null
  promoterPledgePct: number | null
  business: Business
}

const fy = (values: Array<[number | null, number | null]>): FinYear[] =>
  ['FY2022', 'FY2023', 'FY2024', 'FY2025', 'FY2026'].map((period, i) => ({
    period,
    revenue: values[i]?.[0] ?? null,
    netProfit: values[i]?.[1] ?? null,
  }))

export const SEED_STOCKS: SeedStock[] = [
  {
    symbol: 'ICICIBANK', name: 'ICICI Bank', industry: 'Financial services', status: 'approved', lotSize: 700, isLender: true,
    financials: fy([[47467, 23339], [62128, 31896], [74306, 40888], [81165, 47227], [88075, 50147]]),
    debtToEquity: null, promoterPledgePct: 0,
    business: { durability: 'Strong', aiImpact: 'Helps: lowers the cost of lending checks and service', watch: 'Chief executive succession; lending margin slipped to 4.18%', revenueLabel: 'Net interest income' },
  },
  {
    symbol: 'NESTLEIND', name: 'Nestle India', industry: 'Consumer goods', status: 'approved', lotSize: null, isLender: false,
    financials: fy([[16897, 2391], [null, null], [19563, 3196], [20202, 3208], [23155, 3499]]),
    debtToEquity: null, promoterPledgePct: null,
    business: { durability: 'Strong', aiImpact: 'Little change', watch: 'Food regulator cases on infant formula (Sep-Oct 2026)', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'PIDILITIND', name: 'Pidilite', industry: 'Chemicals', status: 'approved', lotSize: null, isLender: false,
    financials: fy([[9921, 1207], [11799, 1289], [12337, 1747], [13140, 2096], [14601, 2471]]),
    debtToEquity: null, promoterPledgePct: 0,
    business: { durability: 'Strong', aiImpact: 'Little change', watch: 'New competitors in waterproofing', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'TITAN', name: 'Titan', industry: 'Jewellery and watches', status: 'approved', lotSize: null, isLender: false,
    financials: fy([[28799, 2198], [40575, 3274], [51084, 3496], [60456, 3337], [87584, 5073]]),
    debtToEquity: 1.5, promoterPledgePct: 0,
    business: { durability: 'Strong', aiImpact: 'Helps a little', watch: 'Gold-on-lease and borrowings rising; lab-grown diamonds', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'MARICO', name: 'Marico', industry: 'Consumer goods', status: 'approved', lotSize: null, isLender: false,
    financials: fy([[9512, 1255], [9764, 1322], [9653, 1502], [10831, 1658], [13611, 1813]]),
    debtToEquity: 0.09, promoterPledgePct: 0,
    business: { durability: 'Strong', aiImpact: 'Little change', watch: 'Depends on two brands; Bangladesh exposure', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'TORNTPHARM', name: 'Torrent Pharma', industry: 'Healthcare', status: 'watching', lotSize: null, isLender: false,
    financials: fy([[8508, 777], [9620, 1245], [10728, 1656], [11516, 1911], [13980, 2138]]),
    debtToEquity: null, promoterPledgePct: null,
    business: { durability: 'Strong', aiImpact: 'Little change', watch: 'Borrowings rose from 3,202 to 15,026 crore for an acquisition', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'PHOENIXLTD', name: 'Phoenix Mills', industry: 'Realty', status: 'watching', lotSize: null, isLender: false,
    financials: fy([[1460, 268], [2616, 1478], [3972, 1333], [3807, 1307], [4418, 1557]]),
    debtToEquity: 0.47, promoterPledgePct: 0,
    business: { durability: 'Strong', aiImpact: 'Little change', watch: 'Debt rising to buy out a partner', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'INDHOTEL', name: 'Indian Hotels', industry: 'Hotels', status: 'watching', lotSize: null, isLender: false,
    financials: fy([[3056, -265], [5810, 1053], [6769, 1330], [8335, 2038], [9689, 2247]]),
    debtToEquity: null, promoterPledgePct: null,
    business: { durability: 'Strong', aiImpact: 'Little change', watch: 'Earnings swing with the travel cycle', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'KEI', name: 'KEI Industries', industry: 'Cables and wires', status: 'watching', lotSize: null, isLender: false,
    financials: fy([[5727, 376], [6912, 477], [8104, 581], [9736, 696], [11748, 918]]),
    debtToEquity: 0.05, promoterPledgePct: 0,
    business: { durability: 'Moderate', aiImpact: 'Helps indirectly: data centres need cables', watch: 'Large new entrants adding capacity', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'COFORGE', name: 'Coforge', industry: 'IT services', status: 'rejected', lotSize: null, isLender: false,
    financials: fy([[6432, 715], [8015, 745], [9009, 836], [12073, 936], [16403, 1745]]),
    debtToEquity: 0.27, promoterPledgePct: 0,
    business: { durability: 'Moderate', aiImpact: 'Hurts: AI is cutting prices for its core work', watch: 'Growth by acquisition; chairman resigned in Sep 2026', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'SOLARINDS', name: 'Solar Industries', industry: 'Explosives and defence', status: 'rejected', lotSize: null, isLender: false,
    financials: fy([[3948, 455], [6923, 811], [6070, 875], [7540, 1288], [9838, 1737]]),
    debtToEquity: null, promoterPledgePct: 1.5,
    business: { durability: 'Moderate', aiImpact: 'Helps a little', watch: 'Large debt-funded acquisition; ratings on watch', revenueLabel: 'Revenue' },
  },
  {
    symbol: 'NAVINFLUOR', name: 'Navin Fluorine', industry: 'Chemicals', status: 'rejected', lotSize: null, isLender: false,
    financials: fy([[1453, 263], [2077, 375], [2065, 270], [2349, 289], [3314, 664]]),
    debtToEquity: 0.28, promoterPledgePct: 0,
    business: { durability: 'Moderate', aiImpact: 'Helps a little', watch: 'Lumpy profits; low promoter stake; management churn', revenueLabel: 'Revenue' },
  },
]

export interface Snapshot {
  symbol: string
  last: number
  asof: string
  ref: number
  below: number
  falls10: number
  rec12: number
  longest: number
  maxdd: number
  ruledrop: number | null
  years: number
  hist: number[]
}

export const SNAPSHOT = snapshot as Snapshot[]

export const DEFAULT_SETTINGS: Settings = {
  paperCapital: 2000000,
  perStockCapPct: 20,
  levels: [10, 20, 30],
  parts: [1, 2, 3],
  hardExitPct: 40,
  pauseDrawdownPct: 25,
  killSwitch: false,
  alwaysOn: true,
  realLocked: true,
  broker: null,
}

export const DEMO_EMAIL = 'demo@steady.app'
export const DEMO_PASSWORD = 'paper-trading'
export const MOCK_NOW = '2026-11-17T15:25:00+05:30'

const HORIZON_ROW = [1, 3, 6, 12]
/** Sample odds: `base` is the 12-month chance of +20%; nearer times and bigger targets get less. */
const odds = (level: number, market: MarketState, steadyOnly: boolean, events: number, base: number): Odds => ({
  level, market, steadyOnly, events, eventsWithYear: events - 5, higherAfter12mPct: base, fellFurtherPct: market === 'fine' ? 50 : 34,
  chances: [5, 10, 20, 30, 40].flatMap((targetPct, t) =>
    HORIZON_ROW.map((months, h) => {
      const pct = Math.max(0, Math.min(100, Math.round(base - 12 * t + 6 - 15 * (3 - h))))
      return { targetPct, months, hits: Math.round((pct * events) / 100), total: events, pct, low: Math.max(0, pct - 8), high: Math.min(100, pct + 6) }
    }),
  ),
})

const why = (below: number, high: string, worstDay: number, past: string): Evidence[] => [
  { label: 'The whole market is in a fall', met: false, detail: 'Nifty is 2.1% below its 1-year high; a market-wide fall starts at 10%.' },
  { label: 'The market fall is deep (15% or more)', met: false, detail: 'This is the case with the best record in both test periods.' },
  { label: 'The stock has fallen 25% or more', met: below >= 25, detail: `It is ${below.toFixed(1)}% below its 1-year high of ${high}.` },
  { label: 'A steady, growing business', met: false, detail: 'Profit fell 10% or more in a year.' },
  { label: 'No sign of a demerger or split', met: worstDay < 35, detail: `Its biggest one-day drop in the last year was ${worstDay.toFixed(0)}%.` },
  { label: 'Similar falls usually ended higher', met: false, detail: past },
]
const PAST_40 = '589 past falls like this: 51% were higher after 6 months, 50% after a year, and 63% fell another 20% first.'
const PAST_20 = '3,360 past falls like this: 56% were higher after 6 months, 58% after a year, and 48% fell another 20% first.'

const STEADY: Quality = { passes: true, years: 'FY2023-FY2026', revenueGrowthPct: 18.4, profitGrowthPct: 21.2, reasons: [] }
const UNSTEADY: Quality = { passes: false, years: 'FY2023-FY2026', revenueGrowthPct: 4.1, profitGrowthPct: null, reasons: ['Profit fell 10% or more in a year', 'Revenue grew less than 8% a year'] }

// Sample screen: odds close to the measured ones in the research log; the rows are examples.
export const MOCK_SCREEN: Screen = {
  id: 'screen-sample', createdAt: MOCK_NOW, universe: 501, priced: 499, marketBelowPct: 2.1, market: 'fine',
  odds: [20, 25, 30, 35, 40, 50].flatMap((level) =>
    (['deep', 'down', 'fine'] as const).flatMap((market) =>
      [false, true].map((steady) => odds(level, market, steady, market === 'deep' ? 120 : market === 'down' ? 300 : 900, (market === 'deep' ? 92 : market === 'down' ? 73 : 64) + (level - 20) / 5)),
    ),
  ),
  signals: [] as Signal[],
  marketSeries: [] as MarketPoint[],
  rows: [
    { symbol: 'VEDL', name: 'Vedanta', industry: 'Metals & Mining', lastPrice: 236.35, priceAsOf: '2026-11-17', yearHigh: 787.5, belowPct: 70, level: 40, ownFalls: 10, ownHigherAfterYear: 5, ownFallsWithYear: 9, worstDayPct: 62, quality: UNSTEADY, confidence: 'low', evidence: why(70, '788', 62, PAST_40) },
    { symbol: 'KPITTECH', name: 'KPIT Technologies', industry: 'Information Technology', lastPrice: 520.6, priceAsOf: '2026-11-17', yearHigh: 1269.8, belowPct: 59, level: 40, ownFalls: 7, ownHigherAfterYear: 5, ownFallsWithYear: 7, worstDayPct: 9.5, quality: STEADY, confidence: 'low', evidence: why(59, '1,270', 9.5, PAST_40) },
    { symbol: 'PIIND', name: 'PI Industries', industry: 'Chemicals', lastPrice: 1603.2, priceAsOf: '2026-11-17', yearHigh: 3560.5, belowPct: 55, level: 40, ownFalls: 7, ownHigherAfterYear: 5, ownFallsWithYear: 7, worstDayPct: 11, quality: UNSTEADY, confidence: 'low', evidence: why(55, '3,561', 11, PAST_40) },
    { symbol: 'SWIGGY', name: 'Swiggy', industry: 'Consumer Services', lastPrice: 179.14, priceAsOf: '2026-11-17', yearHigh: 416.5, belowPct: 57, level: 40, ownFalls: 2, ownHigherAfterYear: 0, ownFallsWithYear: 0, worstDayPct: 8, quality: UNSTEADY, confidence: 'low', evidence: why(57, '417', 8, PAST_40) },
    { symbol: 'NESTLEIND', name: 'Nestle India', industry: 'Consumer goods', lastPrice: 1294.4, priceAsOf: '2026-11-17', yearHigh: 1680, belowPct: 23, level: 20, ownFalls: 3, ownHigherAfterYear: 3, ownFallsWithYear: 3, worstDayPct: 5, quality: STEADY, confidence: 'low', evidence: why(23, '1,680', 5, PAST_20) },
  ],
}

/** A sample market path: a deep fall in early 2020 and a smaller one in 2022, weekly points. */
export const MOCK_MARKET: MarketPoint[] = Array.from({ length: 160 }, (_, i) => {
  const close = 10000 + i * 40 - (i >= 58 && i < 72 ? 3000 : 0) - (i >= 100 && i < 110 ? 1200 : 0)
  const day = new Date(Date.UTC(2019, 0, 7 + i * 7)).toISOString().slice(0, 10)
  return { day, close, belowPct: i >= 58 && i < 72 ? 28 : i >= 100 && i < 110 ? 11 : 1 }
})
MOCK_SCREEN.marketSeries = MOCK_MARKET
MOCK_SCREEN.signals = [
  { symbol: 'TITAN', name: 'Titan', day: '2020-03-23', price: 900, belowPct: 41.2, marketBelowPct: 38.1, steady: true, best: [12.5, 35.1, 61.0, 96.4], end12m: 88.2, worst12m: -4.1 },
  { symbol: 'KPITTECH', name: 'KPIT Technologies', day: '2020-03-12', price: 70, belowPct: 27.0, marketBelowPct: 22.4, steady: true, best: [3.1, 18.0, 44.0, 120.0], end12m: 101.0, worst12m: -25.0 },
  { symbol: 'VEDL', name: 'Vedanta', day: '2020-03-12', price: 100, belowPct: 30.0, marketBelowPct: 22.4, steady: false, best: [1.0, 9.0, 15.0, 18.0], end12m: -2.0, worst12m: -31.0 },
  { symbol: 'NESTLEIND', name: 'Nestle India', day: '2026-10-30', price: 1200, belowPct: 25.5, marketBelowPct: 15.2, steady: true, best: [6.0, null, null, null], end12m: null, worst12m: null },
]
