// Every fixed name, label and message the interface uses, in one place.
import type { MarketState } from './api/types'

export const SESSION_KEY = 'steady.session'
export const SCAN_URL = '/api/algos/drawdown-reversion'
export const PRICES_URL = '/api/prices'
export const INDICES_URL = '/api/indices'
export const LOGOS_URL = '/api/logos'
export const AGENT_URL = '/api/agent'
export const OWNER_HEADER = 'X-Steady-Admin'
export const SYMBOLS_URL = '/api/symbols'
export const CANDLES_URL = '/api/candles'
export const SNAPSHOTS_URL = '/api/snapshots'
/** The list of stocks with futures and options on NSE, kept with the index lists. */
export const FNO_NAME = 'F&O stocks'
export const POLL_MS = 1000
export const SCREEN_POLL_TRIES = 180
export const DEMERGER_DROP_PCT = 35
export const LIVE_MODE = 'live'
export const BANNER_MOCK = 'Sample data for trying the app. Nothing here is advice, and nothing is sent to a broker.'
export const BANNER_LIVE = 'Prices and results come from public sources (daily closes, not real time). This shows history, not a promise, and nothing is sent to a broker.'
export const MOCK_DELAY_MS = 150
export const DEFAULT_ERROR = 'Something went wrong.'
export const SIGN_IN_ERROR = 'Could not sign in.'

export const ROUTES = {
  signIn: '/sign-in',
  algos: '/algos',
  drawdownReversion: '/algos/drawdown-reversion',
  optionsAgent: '/algos/options-agent',
  charts: '/charts',
  recordings: '/recordings',
} as const

export type AlgoGroup = 'stock' | 'option'
export interface AlgoEntry {
  name: string
  group: AlgoGroup
  /** Missing for an algo that is planned but not built. */
  to?: string
  about: string
}
/** One entry per algo; each new algo gets its own page and a line here. */
export const ALGOS: readonly AlgoEntry[] = [
  { name: 'Drawdown Reversion', group: 'stock', to: ROUTES.drawdownReversion, about: 'Buys steady companies after a deep fall, when the whole market has fallen too.' },
  { name: 'Next stock algo', group: 'stock', about: 'Planned.' },
  { name: 'Options agent', group: 'option', to: ROUTES.optionsAgent, about: 'Paper-sells hedged Nifty option spreads when its conviction score is high, inside every AGENTS.md limit.' },
]
export const ALGO_GROUPS: Record<AlgoGroup, string> = { stock: 'Stock algos', option: 'Option algos' }

export const SCREEN_CAVEAT = 'Chances are how often it happened after similar falls since 2016, across these stocks. They describe the past and are not a promise. The list holds today\u2019s index members only, so companies that failed and left the index are missing and the real figures are somewhat worse.'
export const MARKET_ROW_LABEL: Record<MarketState, string> = { deep: 'Deep fall (15% or more)', down: 'In a fall (10 to 15%)', fine: 'Not in a fall' }
export const MARKET_KIND = { deep: 'good', down: 'accent', fine: 'neutral' } as const
export const PRICES_NOT_LIVE = 'Prices are daily closing prices from a public source, not real time.'
export const LEVELS = [20, 25, 30, 35, 40, 50] as const
/** The scan lists stocks down this much or more; the fall filter runs from here to 100%. */
export const FALL_FLOOR = 20
export const FALL_CEILING = 100
export const FALL_PRESETS: [number, number][] = [[20, 100], [25, 100], [30, 50], [40, 100], [50, 100]]
export const TARGETS = [5, 10, 20, 30, 40] as const
export const HORIZONS = [1, 3, 6, 12] as const
export const DEEP_FALL_PCT = 15
export const SIGNAL_NOTE = 'A past signal is a stock closing 25% or more below its 1-year high while Nifty was 15% or more below its own. "Steady" uses today\u2019s results, so it flatters old signals.'
export const ODDS_NOTE = 'Each cell: how often a stock that had fallen this far rose by the target within the time, from that day\u2019s close. The range in brackets is where the true rate likely lies (95%); fewer past falls means a wider range.'

// --- Drawdown Reversion page ---
export const SCAN_HOUR_IST = 18
export const SCAN_MINUTE_IST = 30
export const MARKET_SYMBOL = '^NSEI'
export const WATCH_MARKET_PCT = 10
export const BUY_LEVEL_PCT = 25
export const KEY_TARGET_PCT = 20
export const PLAN_CAPITAL = 5_000_000 // the paper capital, ₹50 L
export const PLAN_SLICE = 0.05 // at most 5% in one stock
export const PLAN_STEPS = [0, 10, 20] as const // buy a third now, a third 10% lower, a third 20% lower
export const PLAN_SELL_PCT = 30
export const PLAN_REVIEW_MONTHS = 12
export const BASKET_SIZE = 10
export const BASKET_PER_INDUSTRY = 2
export const FIRST_ROWS = 50
export const RECOVERY_FALL_PCT = 20 // the chart shades recoveries from falls this deep
export const NIFTY_FALL_PCT = 10 // the Nifty table lists market falls this deep
export const MOVE_YEARS = 3
export type Verdict = 'buy' | 'watch' | 'avoid'
export const VERDICT_LABEL: Record<Verdict, string> = { buy: 'Buy', watch: 'Watch', avoid: 'Avoid' }
export const VERDICT_RANK: Record<Verdict, number> = { buy: 3, watch: 2, avoid: 1 }
export const TABS = [
  { id: 'recommendations', label: 'Recommendations' },
  { id: 'basket', label: 'Suggested basket' },
  { id: 'chances', label: 'Chance table' },
  { id: 'signals', label: 'Past signals & charts' },
  { id: 'how', label: 'How it works' },
] as const
export type TabId = (typeof TABS)[number]['id']
export const CALL_TITLE: Record<MarketState, string> = {
  deep: 'Buy signal',
  down: 'Get ready',
  fine: 'Watching',
}
export const CALL_TEXT: Record<MarketState, string> = {
  deep: 'Nifty is in a deep fall, the case with the best record. Buys are steady businesses down 25% or more.',
  down: 'Nifty is in a fall but not a deep one yet. No buys until it is 15% below its high; the watch list is ready.',
  fine: 'Nifty is not in a fall, so there is nothing to buy. Stocks that fall on their own have been close to a coin toss.',
}
export const NO_STOP_NOTE = 'No stop-loss: in the tests a 20% stop cut the share that rose 20% within a year from 94% to 68%. Keep spare money in a liquid fund. This is a rule from past data, not advice.'
export const SCORE_NOTE = 'Score = how many of 100 similar past falls rose 20% within a year (same fall size, same market state, same kind of business), since 2016. Buy needs a deep market fall, a 25% fall and a steady business.'
export const TRACK_NOTE = 'Track record: every past Buy signal (a steady business down 25% or more while Nifty was 15% or more down). The business check uses today\u2019s results, so it flatters the past.'
export const MOVE_NOTE = 'Weekly moves over the last 3 years. Match is how closely the two move together, from 0 (not at all) to 1 (in step).'
export const HOW_IT_WORKS = [
  'Every weekday after the close it checks about 500 stocks (the Nifty 500) and Nifty itself.',
  'A stock is in a fall when it closes 20% or more below its highest close of the last year.',
  'Buy needs all of: Nifty 15% or more below its 1-year high, the stock 25% or more below its own, a steady, growing business (four years of results), and no one-day drop of 35% or more (a demerger or split).',
  'Watch: a steady business down 25% or more while the market is not yet in a deep fall. It becomes a Buy if Nifty falls far enough.',
  'Avoid: everything else. The business is not steady, or the fall is under 25%.',
  'The score is the share of similar past falls that rose 20% within a year. The plan buys in thirds and sells at +30%; it never places an order.',
] as const
export const SIZE_LABEL = { large: 'Large', mid: 'Mid', small: 'Small', '': '' } as const
export const CAUSE_TITLE = {
  sector: 'Mainly its industry fell',
  earnings: 'Mainly weaker results',
  shock: 'Mainly a sudden one-day drop (news)',
  valuation: 'Mainly the price cooled while results held up',
  '': 'Cause not known',
} as const
export const WHY_NOTE = 'Rules on public numbers, no AI: the fall is set against Nifty and the same industry over the same days, the latest quarter against a year earlier, and the biggest one-day drops with their volume. Check the news on those dates.'
export const NSE_QUOTE_URL = 'https://www.nseindia.com/get-quotes/equity?symbol='
export const SCREENER_URL = 'https://www.screener.in/company/'

// Support and resistance (reference levels; no tested edge, see BACKTEST_RESULTS.md 2026-12-05)
export const LEVEL_LOOKBACK_DAYS = 504 // about 2 years of trading days
export const SWING_DAYS = 10 // a turning point is the lowest (highest) close 10 days either side
export const ZONE_PCT = 3 // turning points within 3% of each other form one zone
export const MAX_ZONES = 3
export const VOLUME_BINS = 24
export const SHORT_AVG_DAYS = 20
export const NORMAL_VOLUME_DAYS = 50
export const RECENT_VOLUME_DAYS = 5
export const BOUNCE_TARGET_PCT = 10
export const BOUNCE_MONTHS = 3
export const BOUNCE_HIGH_PCT = 80
export const BOUNCE_MEDIUM_PCT = 65
export const LEVELS_NOTE =
  'Levels are where the price turned before, from the last 2 years of daily closes. Tested on 2013-2026: buying near a support level did not raise the odds, so they are for placing buy steps and seeing nearby ceilings, not for the confidence.'
export const TURN_NOTE =
  'Tested on 2013-2026: waiting for a bounce, a close above the 20-day average or a volume pattern gave the same odds as buying at once. Shown for information; buying in thirds handles timing.'

// --- Options agent page ---
export const AGENT_TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'decisions', label: 'Decisions' },
  { id: 'learning', label: 'Learning' },
  { id: 'data', label: 'Data' },
  { id: 'ask', label: 'Ask' },
] as const
export type AgentTabId = (typeof AGENT_TABS)[number]['id']
export const AGENT_RUNS_IST = '19:15, 21:15 and 23:15 IST on weekdays'
export const STRUCTURE_LABEL: Record<string, string> = { bull_put: 'Bull put spread', bear_call: 'Bear call spread', iron_condor: 'Iron condor' }
export const DECISION_LABEL: Record<string, string> = { opened: 'Opened', blocked: 'Blocked by a rule', no_action: 'No trade' }
export const EXIT_LABEL: Record<string, string> = {
  profit_target: 'Profit target',
  stop_loss: 'Stop loss',
  strike_touched: 'Short strike touched',
  time_exit: 'Time exit',
  loss_limit_hit: 'Loss limit hit',
}
/** Conviction bands for the learning table. */
export const CONVICTION_BANDS: readonly [number, number][] = [[50, 60], [60, 70], [70, 101]]
export const MIN_TRADES_TO_JUDGE = 20
export const AGENT_LEARNING_NOTE = 'The agent does not change its own rules or weights. This page shows which parts of the score went with wins and losses; a change to the weights is tested on paper for 8 weeks and needs the owner\u2019s approval (AGENTS.md sections 3 and 4).'
export const AGENT_QUESTIONS = [
  'How is it doing?',
  'Why no trade today?',
  'What is open?',
  'What does the market say?',
  'What was the worst trade?',
  'Is the kill switch on?',
  'When does it run?',
] as const

// --- Live charts ---
export const CHART_INTERVALS = [
  { id: '1m', label: '1 min', poll: 15_000 },
  { id: '5m', label: '5 min', poll: 20_000 },
  { id: '15m', label: '15 min', poll: 30_000 },
  { id: '1h', label: '1 hour', poll: 60_000 },
  { id: '1d', label: 'Day', poll: 300_000 },
  { id: '1wk', label: 'Week', poll: 900_000 },
] as const
export type ChartInterval = (typeof CHART_INTERVALS)[number]['id']
export const DEFAULT_SYMBOL = '^NSEI'
/** The chart library's own indicators (KLineChart, Apache-2.0). Main sits on the price pane. */
export const INDICATOR_CATALOG = [
  { name: 'EMA', label: 'EMA', pane: 'main', params: [9, 21, 200] },
  { name: 'MA', label: 'Moving average', pane: 'main', params: [20, 50, 200] },
  { name: 'BOLL', label: 'Bollinger bands', pane: 'main', params: [20, 2] },
  { name: 'SAR', label: 'Parabolic SAR', pane: 'main', params: [2, 2, 20] },
  { name: 'VOL', label: 'Volume', pane: 'sub', params: [5, 10, 20] },
  { name: 'RSI', label: 'RSI', pane: 'sub', params: [14] },
  { name: 'MACD', label: 'MACD', pane: 'sub', params: [12, 26, 9] },
  { name: 'DMI', label: 'ADX / DMI', pane: 'sub', params: [14, 14] },
  { name: 'KDJ', label: 'Stochastic (KDJ)', pane: 'sub', params: [9, 3, 3] },
  { name: 'CCI', label: 'CCI', pane: 'sub', params: [20] },
  { name: 'OBV', label: 'On-balance volume', pane: 'sub', params: [30] },
  { name: 'WR', label: 'Williams %R', pane: 'sub', params: [14] },
  { name: 'ROC', label: 'Rate of change', pane: 'sub', params: [12, 6] },
  { name: 'TRIX', label: 'TRIX', pane: 'sub', params: [12, 9] },
] as const
export const DEFAULT_INDICATORS = ['EMA', 'VOL', 'RSI', 'MACD']
export const PRICE_COLUMNS = ['time', 'open', 'high', 'low', 'close', 'volume'] as const
export const CHART_NOTE = 'Prices from Yahoo Finance are delayed and unofficial: fine for study, not for placing trades. Real-time prices come with the Dhan feed.'
export const RECORD_HELP = 'Record is on: drag across the chart to pick a period. Pick as many as you like, then save them together.'
