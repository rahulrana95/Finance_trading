/**
 * Names and numbers shared with the API. The values live in koshava/contract/enums.json;
 * contract.spec.ts fails if anything here drifts from that file.
 */
import contract from '../../../../contract/enums.json';

type Values<T> = T[keyof T];

export const Action = { ENTER: 'enter', NO_ENTRY: 'no_entry', ERROR: 'error' } as const;
export type Action = Values<typeof Action>;

export const Freshness = { FRESH: 'fresh', STALE: 'stale' } as const;
export type Freshness = Values<typeof Freshness>;

export const Market = { OPEN: 'open', CLOSED: 'closed' } as const;
export type Market = Values<typeof Market>;

export const Stage = { PAPER_CANDIDATE: 'paper_candidate', RESEARCH: 'research' } as const;
export type Stage = Values<typeof Stage>;

export const Side = { BUY: 'buy', SELL: 'sell' } as const;
export type Side = Values<typeof Side>;

export const OptionType = { PUT: 'PE', CALL: 'CE' } as const;
export type OptionType = Values<typeof OptionType>;

export const Mode = { PAPER: 'paper', LIVE: 'live' } as const;
export type Mode = Values<typeof Mode>;

export const AlgoKind = { OPTIONS: 'options', STOCKS: 'stocks' } as const;
export type AlgoKind = Values<typeof AlgoKind>;

export const ENUMS = { Action, Freshness, Market, Stage, Side, OptionType, Mode, AlgoKind } as const;

/** Every shared number, read straight from the contract file. */
export const C = contract.constants;

export const CONTRACT = contract;
