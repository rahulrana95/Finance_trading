// Sample data for the interface when it runs without the server.
import type { AgentSnapshot, Bar, ChartSymbol, Cause, Evidence, FallWhy, IndexList, MarketPoint, MarketState, Odds, Quality, Recovery, Screen, Signal } from '../types'

export const DEMO_EMAIL = 'demo@steady.app'
export const DEMO_PASSWORD = 'paper-trading'
export const MOCK_NOW = '2026-11-17T15:25:00+05:30'

const HORIZON_ROW = [1, 3, 6, 12]
/** Sample recovery rows for the last 3, 5 and 10 years. */
export const recovery = (times: number, back: number, avg: number, rose: number): Recovery[] =>
  [3, 5, 10].map((years, i) => ({
    years, times: times * (i + 1), back: back * (i + 1), avgMonths: avg + i, fastestMonths: 0.8, slowestMonths: avg * 4 + i, rose20Pct: rose, withYear: times * (i + 1) - 1,
  }))
/** Sample odds: `base` is the 12-month chance of +20%; nearer times and bigger targets get less. */
const odds = (level: number, market: MarketState, steadyOnly: boolean, events: number, base: number): Odds => ({
  level, market, steadyOnly, events, eventsWithYear: events - 5, higherAfter12mPct: base, fellFurtherPct: market === 'fine' ? 50 : 34,
  recovery: recovery(Math.round(events / 20), Math.round(events / 25), market === 'deep' ? 6.3 : 9.1, Math.min(100, Math.round(base))),
  chances: [5, 10, 20, 30, 40].flatMap((targetPct, t) =>
    HORIZON_ROW.map((months, h) => {
      const pct = Math.max(0, Math.min(100, Math.round(base - 12 * t + 6 - 15 * (3 - h))))
      return { targetPct, months, hits: Math.round((pct * events) / 100), total: events, pct, low: Math.max(0, pct - 8), high: Math.min(100, pct + 6) }
    }),
  ),
})

/** Sample "why it fell": the peak, the market and industry over the same days, results and big drops. */
const fell = (peakPrice: number, nifty: number, sector: number | null, revenue: number | null, profit: number | null, cause: Cause): FallWhy => ({
  peakDay: '2025-12-02', peakPrice, niftyPct: nifty, sectorPct: sector, sectorPeers: sector === null ? 0 : 6, quarter: revenue === null ? '' : '2026-09-30',
  revenueYoyPct: revenue, profitYoyPct: profit, cause,
  drops: cause === 'valuation' ? [] : [{ day: '2026-05-14', pct: -12.4, volumeTimes: 6.1 }, { day: '2026-08-07', pct: -6.2, volumeTimes: null }],
})
const CR = 1e7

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
    { symbol: 'VEDL', name: 'Vedanta', industry: 'Metals & Mining', lastPrice: 236.35, priceAsOf: '2026-11-17', yearHigh: 787.5, belowPct: 70, level: 40, ownFalls: 10, ownHigherAfterYear: 5, ownFallsWithYear: 9, worstDayPct: 62, quality: UNSTEADY, confidence: 'low', ownRecovery: recovery(1, 1, 7.2, 50), marketCap: 92400 * CR, size: 'large', tradedValue: 410 * CR, volume: 1.7e7, why: fell(787.5, -2.1, -18.4, -14.2, -48, 'earnings'), evidence: why(70, '788', 62, PAST_40) },
    { symbol: 'KPITTECH', name: 'KPIT Technologies', industry: 'Information Technology', lastPrice: 520.6, priceAsOf: '2026-11-17', yearHigh: 1269.8, belowPct: 59, level: 40, ownFalls: 7, ownHigherAfterYear: 5, ownFallsWithYear: 7, worstDayPct: 9.5, quality: STEADY, confidence: 'low', ownRecovery: recovery(1, 1, 5.3, 100), marketCap: 14270 * CR, size: 'mid', tradedValue: 96.4 * CR, volume: 1.85e6, why: fell(1269.8, -2.1, -52.3, 4.1, 2.0, 'sector'), evidence: why(59, '1,270', 9.5, PAST_40) },
    { symbol: 'PIIND', name: 'PI Industries', industry: 'Chemicals', lastPrice: 1603.2, priceAsOf: '2026-11-17', yearHigh: 3560.5, belowPct: 55, level: 40, ownFalls: 7, ownHigherAfterYear: 5, ownFallsWithYear: 7, worstDayPct: 11, quality: UNSTEADY, confidence: 'low', ownRecovery: recovery(0, 0, 0, 0).map((r) => ({ ...r, times: 0, back: 0, avgMonths: null, fastestMonths: null, slowestMonths: null, rose20Pct: null, withYear: 0 })), marketCap: 24300 * CR, size: 'mid', tradedValue: 38 * CR, volume: 2.4e5, why: fell(3560.5, -2.1, null, -11.5, -9, 'earnings'), evidence: why(55, '3,561', 11, PAST_40) },
    { symbol: 'SWIGGY', name: 'Swiggy', industry: 'Consumer Services', lastPrice: 179.14, priceAsOf: '2026-11-17', yearHigh: 416.5, belowPct: 57, level: 40, ownFalls: 2, ownHigherAfterYear: 0, ownFallsWithYear: 0, worstDayPct: 8, quality: UNSTEADY, confidence: 'low', ownRecovery: recovery(1, 0, 0, 0), marketCap: 4120 * CR, size: 'small', tradedValue: 0.45 * CR, volume: 2.5e4, why: fell(416.5, -2.1, -8.3, null, null, 'shock'), evidence: why(57, '417', 8, PAST_40) },
    { symbol: 'NESTLEIND', name: 'Nestle India', industry: 'Consumer goods', lastPrice: 1294.4, priceAsOf: '2026-11-17', yearHigh: 1680, belowPct: 23, level: 20, ownFalls: 3, ownHigherAfterYear: 3, ownFallsWithYear: 3, worstDayPct: 5, quality: STEADY, confidence: 'low', ownRecovery: recovery(1, 1, 3.1, 100), marketCap: null, size: '', tradedValue: 52 * CR, volume: 4.0e5, why: fell(1680, -2.1, -6.0, 3.2, 1.1, 'valuation'), evidence: why(23, '1,680', 5, PAST_20) },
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

/** Sample daily closes: Nifty follows the market path; a stock swings 1.5 times as much and has a fresh fall at the end. */
export const MOCK_DAILY_NIFTY = MOCK_MARKET.map((p) => ({ day: p.day, close: p.close }))
export const MOCK_DAILY_STOCK = MOCK_MARKET.map((p, i) => ({
  day: p.day,
  close: Math.round((100 + (p.close / 100 - 100) * 1.5 + 6 * Math.sin(i / 3)) * (i >= 150 ? 0.7 : 1) * 100) / 100,
  volume: 1e6 * (1 + (i % 7) / 10) * (i >= 155 ? 2 : 1),
}))

const member = (symbol: string, company: string, industry: string) => ({ symbol, company, industry, isin: `INE${symbol.slice(0, 6).padEnd(6, '0')}01` })
const KPIT = member('KPITTECH', 'KPIT Technologies Ltd.', 'Information Technology')
const PI = member('PIIND', 'PI Industries Ltd.', 'Chemicals')
const VEDANTA = member('VEDL', 'Vedanta Ltd.', 'Metals & Mining')
const NESTLE = member('NESTLEIND', 'Nestle India Ltd.', 'Fast Moving Consumer Goods')
const SWIG = member('SWIGGY', 'Swiggy Ltd.', 'Consumer Services')
/** Sample NSE index lists. */
export const MOCK_INDICES: IndexList[] = [
  { name: 'Nifty 50', group: 'Broad', fetchedAt: MOCK_NOW, members: [NESTLE] },
  { name: 'Nifty 100', group: 'Broad', fetchedAt: MOCK_NOW, members: [NESTLE, VEDANTA, SWIG] },
  { name: 'Nifty Midcap 150', group: 'Size', fetchedAt: MOCK_NOW, members: [KPIT, PI] },
  { name: 'Nifty IT', group: 'Sector', fetchedAt: MOCK_NOW, members: [KPIT] },
  { name: 'Nifty Metal', group: 'Sector', fetchedAt: MOCK_NOW, members: [VEDANTA] },
  { name: 'F&O stocks', group: 'Derivatives', fetchedAt: MOCK_NOW, members: [{ ...KPIT, lot: 400 }, { ...VEDANTA, lot: 1150 }, { ...PI, lot: null }] },
]

// --- Options paper agent: a small sample snapshot (made up, for trying the page) ---
const part = (name: string, points: number, most: number, detail: string) => ({ name, points, most, detail })
const PARTS = [
  part('Beyond the expected move', 22.5, 25, 'Short strike is 1.52 expected moves away (expected move to expiry ±2.4%, from ATM IV 14.1%)'),
  part('Open interest wall', 16, 20, 'Biggest put OI between 24800 and the forward: 25000 (52.3 L shares, 80% of the largest put OI)'),
  part('Change in open interest', 9, 15, 'Put writers added 8.1 L shares between 24800 and the forward today (60% of all new put OI)'),
  part('Credit for the risk', 4.4, 15, 'Credit ₹13.10 is 13% of the 100-point hedge'),
  part('Liquidity', 10, 10, 'Thinnest leg traded 61,420 contracts today'),
  part('Delta', 8.4, 15, 'Short delta 0.085 (limit 0.12)'),
]
const candidate = (label: string, score: number, structure = 'bull_put') => ({
  structure,
  label,
  width: '100',
  shortDelta: '0.085',
  score,
  credit: '13.10',
  maxLoss: '5648.50',
})
export const MOCK_AGENT: AgentSnapshot = {
  status: 'running',
  killSwitch: false,
  ranAt: '2026-12-11T15:45:00Z',
  startDay: '2026-12-07',
  note: 'End-of-day paper trading on NSE’s daily F&O file: each day’s decision uses that day’s closing prices and fills at that close, moved against the agent by a modelled spread and slippage, with all charges.',
  asOf: '2026-12-11',
  data: { source: 'NSE F&O daily file (nsearchives)', daysStored: 5, holidays: [], lastDay: '2026-12-11', fetchedAt: '2026-12-11T13:45:00Z', error: '' },
  account: {
    capital: '500000.00',
    equity: '500412.35',
    realised: '310.20',
    unrealised: '102.15',
    openMaxLoss: '5648.50',
    weekLoss: '0.00',
    weekLimit: '5000.00',
    monthDrawdown: '0.00',
    monthLimit: '15000.00',
    remainingBudget: '15000.00',
    limitHit: false,
    marginUsed: '38210.00',
    marginLimit: '300000.00',
    maxDrawdownPct: '0.12',
    worstWeek: '-180.40',
    worstMonth: '310.20',
    trades: 3,
    wins: 2,
    daily: [
      { day: '2026-12-07', equity: '499820.10' },
      { day: '2026-12-08', equity: '499905.55' },
      { day: '2026-12-09', equity: '500160.00' },
      { day: '2026-12-10', equity: '500298.70' },
      { day: '2026-12-11', equity: '500412.35' },
    ],
  },
  open: [
    {
      id: 4,
      structure: 'bull_put',
      label: '24800 sold, 24700 bought',
      legs: [
        { side: 'buy', strike: '24700', type: 'PE', lots: 1 },
        { side: 'sell', strike: '24800', type: 'PE', lots: 1 },
      ],
      expiry: '2026-12-22',
      opened: '2026-12-11',
      lotSize: 65,
      credit: '13.10',
      now: '11.20',
      unrealised: '102.15',
      maxProfit: '851.50',
      maxLoss: '5648.50',
      margin: '38210.00',
      stopAt: '39.30',
      targetAt: '6.55',
      conviction: { ...candidate('24800 sold, 24700 bought', 70), parts: PARTS },
    },
  ],
  closed: [
    { id: 3, structure: 'bear_call', label: '26400 sold, 26500 bought', opened: '2026-12-09', closed: '2026-12-11', reasons: ['profit_target'], costs: '198.40', net: '240.60', conviction: 66 },
    { id: 2, structure: 'iron_condor', label: '24600 / 26500 sold, 24500 / 26600 bought', opened: '2026-12-08', closed: '2026-12-10', reasons: ['stop_loss'], costs: '402.10', net: '-180.40', conviction: 58 },
    { id: 1, structure: 'bull_put', label: '24500 sold, 24400 bought', opened: '2026-12-07', closed: '2026-12-09', reasons: ['profit_target'], costs: '199.00', net: '250.00', conviction: 72 },
  ],
  decisions: [
    { day: '2026-12-11', kind: 'opened', details: ['trade 4 bull_put'], reason: 'chose conviction 70, profit at target ₹59', masked: { 'profit target does not cover costs': 11 }, chosen: { ...candidate('24800 sold, 24700 bought', 70), parts: PARTS }, candidates: [candidate('24800 sold, 24700 bought', 70), candidate('26400 sold, 26500 bought', 64, 'bear_call')] },
    { day: '2026-12-10', kind: 'blocked', details: ['max_loss_exceeds_budget: open + new max loss 16955.25 > remaining 15000.00'], reason: 'chose conviction 61, profit at target ₹27', masked: {}, chosen: { ...candidate('24750 sold, 24650 bought', 61), parts: PARTS }, candidates: [] },
    { day: '2026-12-09', kind: 'opened', details: ['trade 3 bear_call'], reason: 'chose conviction 66, profit at target ₹48', masked: {}, chosen: { ...candidate('26400 sold, 26500 bought', 66, 'bear_call'), parts: PARTS.map((p) => ({ ...p, points: p.points * 0.9 })) }, candidates: [] },
    { day: '2026-12-08', kind: 'opened', details: ['trade 2 iron_condor'], reason: 'chose conviction 58, profit at target ₹20', masked: {}, chosen: { ...candidate('24600 / 26500 sold, 24500 / 26600 bought', 58, 'iron_condor'), parts: PARTS.map((p) => ({ ...p, points: p.points * 0.5 })) }, candidates: [] },
    { day: '2026-12-07', kind: 'opened', details: ['trade 1 bull_put'], reason: 'chose conviction 72, profit at target ₹62', masked: {}, chosen: null, candidates: [] },
    { day: '2026-12-04', kind: 'no_action', details: ['policy proposed nothing'], reason: 'every candidate was masked: 18 profit target does not cover costs', masked: { 'profit target does not cover costs': 18 }, chosen: null, candidates: [] },
  ],
  market: { day: '2026-12-11', expiry: '2026-12-22', forward: 25412.3, atmIv: 0.1405, expectedMovePct: 0.0244, putWall: '25000', callWall: '26000', putCallRatio: 0.94 },
}
export const MOCK_OWNER_TOKEN = 'owner'

// --- Live charts ---
export const MOCK_SYMBOLS: ChartSymbol[] = [
  { symbol: '^NSEI', name: 'Nifty 50', kind: 'index' },
  { symbol: '^NSEBANK', name: 'Nifty Bank', kind: 'index' },
  { symbol: 'RELIANCE.NS', name: 'Reliance Industries', kind: 'stock' },
  { symbol: 'TCS.NS', name: 'Tata Consultancy Services', kind: 'stock' },
]
const STEP_MS: Record<string, number> = { '1m': 60_000, '5m': 300_000, '15m': 900_000, '1h': 3_600_000, '1d': 86_400_000, '1wk': 604_800_000 }
export const MOCK_BAR_COUNT = 400

/** A made-up but steady price path: same bars every time for the same symbol and interval. */
export function mockBars(symbol: string, interval: string, end: number = Date.parse(MOCK_NOW)): Bar[] {
  const step = STEP_MS[interval] ?? STEP_MS['1d']!
  const base = symbol.startsWith('^') ? 24_000 : 1_400
  return Array.from({ length: MOCK_BAR_COUNT }, (_, i) => {
    const wave = Math.sin(i / 12) * 0.04 + Math.sin(i / 3) * 0.006 + i * 0.0004
    const c = Math.round(base * (1 + wave) * 100) / 100
    const o = Math.round(base * (1 + wave - Math.cos(i / 2) * 0.004) * 100) / 100
    return { t: end - (MOCK_BAR_COUNT - 1 - i) * step, o, h: Math.max(o, c) * 1.003, l: Math.min(o, c) * 0.997, c, v: 1_000_000 + ((i * 7919) % 500_000) }
  })
}
