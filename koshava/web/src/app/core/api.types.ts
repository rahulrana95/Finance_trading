import { Action, AlgoKind, Freshness, Market, Mode, OptionType, Side, Stage } from './contract';

export interface AppConfig {
  googleClientId: string;
  mode: Mode;
}

export interface Me {
  email: string;
  mode: Mode;
}

export interface Leg {
  side: Side;
  strike: number;
  option: OptionType;
}

/** One stock on a stock algo's list (a suggestion; Koshava sends no orders). */
export interface StockPick {
  symbol: string;
  industry: string;
  rank: number;
  momentumPct: number;
  price: number;
  shares: number;
}

export interface Decision {
  action: Action;
  freshness: Freshness;
  checkedAt: string;
  reasons: string[];
  watch: string[];
  warnings: string[];
  legs: Leg[];
  day: string | null;
  close: number | null;
  expiry: string | null;
  daysToExpiry: number | null;
  stocks: StockPick[];
  /** Stock algos: the next monthly check (yyyy-mm-dd). */
  nextCheck: string | null;
}

export interface AlgoCard {
  id: string;
  name: string;
  fullName: string;
  trade: string;
  stage: Stage;
  kind: AlgoKind;
  hasBacktest: boolean;
  walkForwardPct: number | null;
  summary: string;
  today: Decision;
}

export interface AlgoList {
  market: Market;
  mode: Mode;
  algos: AlgoCard[];
}

export interface YearResult {
  year: number;
  trades: number;
  won: number;
  roiPct: number;
  worstTrade: number;
}

export interface Trade {
  entry: string;
  side: string;
  signal: string | null;
  close: number;
  sell: number;
  buy: number;
  expiry: string;
  daysToExpiry: number;
  spotAtExpiry: number;
  credit: number;
  rupees: number;
}

export interface Results {
  generated: string;
  units: number;
  capital: number;
  notes: string[];
  summary: {
    years: YearResult[];
    avgRoiPct: number;
    losingYears: number;
    trades: number;
    won: number;
    worstTrade: { day: string; rupees: number };
    totalRupees: number;
  };
  trades: Trade[];
}

/** One Momentum Rider backtest trade: the entry signal, the exit signal and the result. */
export interface StockTrade {
  symbol: string;
  industry: string;
  entry: string;
  entryPrice: number;
  signal: string;
  /** Null while still held at the end of the backtest. */
  exit: string | null;
  exitPrice: number;
  reason: string;
  shares: number;
  rupees: number;
  returnPct: number;
  days: number;
}

export interface StockResults {
  generated: string;
  kind: 'stocks';
  capital: number;
  notes: string[];
  summary: {
    years: YearResult[];
    avgRoiPct: number;
    cagrPct: number;
    maxDrawdownPct: number;
    losingYears: number;
    trades: number;
    won: number;
    avgReturnPct: number;
    avgDays: number;
    worstTrade: { day: string; rupees: number; symbol: string };
    totalRupees: number;
    exitReasons: Record<string, number>;
    openNow: number;
  };
  trades: StockTrade[];
}

export interface AlgoDetail extends AlgoCard {
  rules: string[];
  results: Results | StockResults | null;
}
