import { Action, Freshness, Market, Mode, OptionType, Side, Stage } from './contract';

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
}

export interface AlgoCard {
  id: string;
  name: string;
  fullName: string;
  trade: string;
  stage: Stage;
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

export interface AlgoDetail extends AlgoCard {
  rules: string[];
  results: Results | null;
}
