// Pure helpers for reading the odds in a scan.
import type { Chance, MarketState, Odds, Screen, ScreenRow } from '../api/types'
import { DEMERGER_DROP_PCT } from '../constants'

/** The odds row for a fall of this depth, in a market state, for all stocks or steady ones. */
export const oddsFor = (screen: Screen, level: number, steady: boolean, market: MarketState = screen.market): Odds | undefined =>
  screen.odds.find((o) => o.level === level && o.market === market && o.steadyOnly === steady)

/** The odds that apply to a fallen stock: its own depth, today's market, its business group. */
export const rowOdds = (screen: Screen, row: ScreenRow): Odds | undefined => oddsFor(screen, row.level, row.quality.passes)

export const cellOf = (odds: Odds | undefined, targetPct: number, months: number): Chance | undefined =>
  odds?.chances.find((c) => c.targetPct === targetPct && c.months === months)

/** A very large one-day drop usually means a demerger or split, not a real fall. */
export const demergerNote = (row: ScreenRow): string | undefined =>
  row.worstDayPct >= DEMERGER_DROP_PCT ? `Fell ${row.worstDayPct.toFixed(0)}% in one day: check for a demerger or split` : undefined
