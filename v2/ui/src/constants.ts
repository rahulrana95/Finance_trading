// Every fixed name, label and message the interface uses, in one place.
import type { Confidence, MarketState } from './api/types'

export const SESSION_KEY = 'steady.session'
export const SCAN_URL = '/api/algos/drawdown-reversion'
export const PRICES_URL = '/api/prices'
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
  drawdownReversion: '/algos/drawdown-reversion',
} as const

/** One entry per algo; each new algo gets its own page and a line here. */
export const NAV_LINKS = [{ to: ROUTES.drawdownReversion, label: 'Drawdown Reversion' }] as const

export const PAGE_NOTE = [
  'Drawdown Reversion buys steady, growing companies after a deep fall, but only when the whole market (Nifty) has fallen 15% or more. It checks about 500 stocks after every weekday close and on demand.',
  'For every stock that has fallen, it shows how often similar falls rose 5 to 40% within 1 to 12 months since 2016, with a likely range. High confidence needs a deep market fall, a 25% fall in the stock, and a steady business; press Evidence on any row to see why.',
] as const
export const SCREEN_CAVEAT = 'Chances are how often it happened after similar falls since 2016, across these stocks. They describe the past and are not a promise. The list holds today\u2019s index members only, so companies that failed and left the index are missing and the real figures are somewhat worse.'
export const MARKET_LABEL: Record<MarketState, string> = { deep: 'Deep market fall', down: 'Market in a fall', fine: 'Market not in a fall' }
export const MARKET_ROW_LABEL: Record<MarketState, string> = { deep: 'Deep fall (15% or more)', down: 'In a fall (10 to 15%)', fine: 'Not in a fall' }
export const MARKET_TEXT: Record<MarketState, string> = {
  deep: 'This is a deep market-wide fall, the case where buying fallen stocks has worked best in every period tested.',
  down: 'The whole market is in a fall. Fallen stocks have done better than usual in this case, but less reliably than in a deep fall.',
  fine: 'The market is not in a fall. Stocks that fall on their own have been close to a coin toss, so treat the list below as a watch list.',
}
export const MARKET_KIND = { deep: 'good', down: 'accent', fine: 'neutral' } as const
export const CONFIDENCE_LABEL: Record<Confidence, string> = { high: 'High', medium: 'Medium', low: 'Low' }
export const CONFIDENCE_KIND = { high: 'good', medium: 'accent', low: 'neutral' } as const
export const CONFIDENCE_RANK: Record<Confidence, number> = { high: 3, medium: 2, low: 1 }
export const NO_HIGH_TEXT = 'High confidence needs all of: a deep market-wide fall (Nifty 15% or more below its 1-year high), a stock down 25% or more, and a steady, growing business. In past falls like that about 9 in 10 rose 20% within a year, but only about half did so within 4 months.'
export const NOT_EVIDENCE_TEXT = 'A stock\u2019s own past recoveries, its size and its long-term trend are not part of the confidence: in the tests they did not change the odds.'
export const PRICES_NOT_LIVE = 'Prices are daily closing prices from a public source, not real time.'
export const STEADY_LABEL = 'Steady, growing'
export const NOT_STEADY_LABEL = 'Not steady'
export const LEVELS = [20, 25, 30, 35, 40, 50] as const
export const TARGETS = [5, 10, 20, 30, 40] as const
export const HORIZONS = [1, 3, 6, 12] as const
export const DEEP_FALL_PCT = 15
export const SIGNAL_NOTE = 'A past signal is a stock closing 25% or more below its 1-year high while Nifty was 15% or more below its own. "Steady" uses today\u2019s results, so it flatters old signals.'
export const ODDS_NOTE = 'Each cell: how often a stock that had fallen this far rose by the target within the time, from that day\u2019s close. The range in brackets is where the true rate likely lies (95%); fewer past falls means a wider range.'
