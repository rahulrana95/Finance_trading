/** Test data shaped like the API's answers. */
import { AlgoCard, AlgoDetail, AlgoList, Decision, Results, StockResults, StockTrade, Trade } from '../app/core/api.types';
import { Action, AlgoKind, Freshness, Market, Mode, OptionType, Side, Stage } from '../app/core/contract';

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
    stocks: [],
    nextCheck: null,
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
    kind: AlgoKind.OPTIONS,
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

/** Momentum Rider's answer on a monthly check day. */
export function stockDecision(extra: Partial<Decision> = {}): Decision {
  return decision({
    action: Action.ENTER,
    reasons: ['Nifty 25,458 vs its 200-day average 24,013: above, so stay invested.'],
    watch: [],
    legs: [],
    expiry: null,
    daysToExpiry: null,
    close: 25458.05,
    stocks: [
      { symbol: 'ATHERENERG', industry: 'Automobile and Auto Components', rank: 1, momentumPct: 106, price: 2145.2, shares: 23 },
      { symbol: 'CUPID', industry: 'Fast Moving Consumer Goods', rank: 2, momentumPct: 101.4, price: 408.45, shares: 122 },
    ],
    nextCheck: '2026-12-31',
    ...extra,
  });
}

export function stockTrade(extra: Partial<StockTrade> = {}): StockTrade {
  return {
    symbol: 'TITAN',
    industry: 'Consumer Durables',
    entry: '2026-06-01',
    entryPrice: 3400,
    signal: 'rank 3, 6-1 month return +40.0%',
    exit: '2026-08-03',
    exitPrice: 3700,
    reason: 'rank 52, outside the top 40',
    shares: 14,
    rupees: 4100,
    returnPct: 8.6,
    days: 63,
    ...extra,
  };
}

export function stockResults(extra: Partial<StockResults> = {}): StockResults {
  return {
    generated: '2026-12-23',
    kind: 'stocks',
    capital: 2000000,
    notes: [],
    summary: {
      years: [{ year: 2026, trades: 3, won: 2, roiPct: 1.2, worstTrade: -9000 }],
      avgRoiPct: 13.9,
      cagrPct: 13.9,
      maxDrawdownPct: -10,
      losingYears: 1,
      trades: 3,
      won: 2,
      avgReturnPct: 6.3,
      avgDays: 77,
      worstTrade: { day: '2024-11-01', rupees: -92532, symbol: 'COCHINSHIP' },
      totalRupees: 7523633,
      exitReasons: { 'out of top 40': 2, 'market below 200-day': 1 },
      openNow: 1,
    },
    trades: [
      stockTrade({ exit: null, reason: 'still held', symbol: 'CUPID' }),
      stockTrade(),
      stockTrade({ symbol: 'SBIN', reason: 'Nifty 22,000 is below its 200-day average 23,000', rupees: -9000, returnPct: -4.2 }),
      stockTrade({ symbol: 'LT', reason: 'held 110 trading days; would pass 6 months before the next check' }),
    ],
    ...extra,
  };
}

export function stockDetail(extra: Partial<AlgoDetail> = {}): AlgoDetail {
  return detail({
    id: 'momentum-rider',
    name: 'Momentum Rider',
    fullName: 'Nifty 500 momentum rotation',
    trade: 'Stocks, delivery',
    kind: AlgoKind.STOCKS,
    hasBacktest: false,
    walkForwardPct: null,
    summary: 'backtest +13.1% a year, worst fall -10.7% (expect about 10%)',
    today: stockDecision(),
    rules: ['Hold the top 20.'],
    results: null,
    ...extra,
  });
}

export function list(extra: Partial<AlgoList> = {}): AlgoList {
  return {
    market: Market.OPEN,
    mode: Mode.PAPER,
    algos: [card(), card({ id: 'swing-pilot', name: 'Swing Pilot', stage: Stage.RESEARCH, walkForwardPct: null })],
    ...extra,
  };
}
