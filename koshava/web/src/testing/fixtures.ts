/** Test data shaped like the API's answers. */
import { AlgoCard, AlgoDetail, AlgoList, Decision, Results, Trade } from '../app/core/api.types';
import { Action, Freshness, Market, Mode, OptionType, Side, Stage } from '../app/core/contract';

/** 15:20 IST, Tuesday 22 Dec 2026. */
export const NOW = new Date('2026-12-22T09:50:00Z');

export function decision(extra: Partial<Decision> = {}): Decision {
  return {
    action: Action.NO_ENTRY,
    freshness: Freshness.FRESH,
    checkedAt: '2026-12-22T09:48:00+00:00',
    reasons: ['no up signal today'],
    watch: ['MACD: a close above about 27,523 turns the bar green'],
    warnings: [],
    legs: [
      { side: Side.BUY, strike: 24850, option: OptionType.PUT },
      { side: Side.SELL, strike: 25050, option: OptionType.PUT },
    ],
    day: '2026-12-22',
    close: 25313.25,
    expiry: '2026-12-29',
    daysToExpiry: 7,
    ...extra,
  };
}

export function trade(extra: Partial<Trade> = {}): Trade {
  return {
    entry: '2026-11-02',
    side: 'PUT',
    signal: null,
    close: 23900,
    sell: 23200,
    buy: 23000,
    expiry: '2026-11-11',
    daysToExpiry: 9,
    spotAtExpiry: 23810.85,
    credit: 20,
    rupees: 150473,
    ...extra,
  };
}

export function results(extra: Partial<Results> = {}): Results {
  return {
    generated: '2026-12-22',
    units: 7475,
    capital: 5000000,
    notes: [],
    summary: {
      years: [
        { year: 2024, trades: 8, won: 8, roiPct: 12.5, worstTrade: 10000 },
        { year: 2025, trades: 7, won: 5, roiPct: -3.2, worstTrade: -553846 },
      ],
      avgRoiPct: 4.65,
      losingYears: 1,
      trades: 15,
      won: 13,
      worstTrade: { day: '2025-07-08', rupees: -553846 },
      totalRupees: 465000,
    },
    trades: [trade(), trade({ entry: '2025-07-08', credit: 30, rupees: -553846 })],
    ...extra,
  };
}

export function card(extra: Partial<AlgoCard> = {}): AlgoCard {
  return {
    id: 'trend-rider',
    name: 'Trend Rider',
    fullName: 'Nifty 50 trend put spread',
    trade: 'Bull put spread',
    stage: Stage.PAPER_CANDIDATE,
    hasBacktest: true,
    walkForwardPct: 7.6,
    summary: 'backtest +21.8% a year',
    today: decision(),
    ...extra,
  };
}

export function detail(extra: Partial<AlgoDetail> = {}): AlgoDetail {
  return { ...card(), rules: ['Sell the put 200 points below.'], results: results(), ...extra };
}

export function list(extra: Partial<AlgoList> = {}): AlgoList {
  return {
    market: Market.OPEN,
    mode: Mode.PAPER,
    algos: [card(), card({ id: 'swing-pilot', name: 'Swing Pilot', stage: Stage.RESEARCH, walkForwardPct: null })],
    ...extra,
  };
}
