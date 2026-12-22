import { C } from './contract';

export interface Payoff {
  units: number;
  maxProfit: number;
  maxLoss: number;
  lossPctOfCapital: number;
  passesCredit: boolean;
}

/** Best and worst case of a credit spread at expiry, before charges. */
export function payoff(
  credit: number,
  lots: number,
  width: number = C.SPREAD_WIDTH_POINTS,
  lotSize: number = C.LOT_SIZE,
): Payoff {
  const safeCredit = Number.isFinite(credit) ? Math.max(0, credit) : 0;
  const units = Math.max(0, Math.floor(lots)) * lotSize;
  const maxLoss = Math.max(0, width - safeCredit) * units;
  return {
    units,
    maxProfit: Math.min(safeCredit, width) * units,
    maxLoss,
    lossPctOfCapital: (maxLoss / C.CAPITAL_RUPEES) * 100,
    passesCredit: safeCredit >= C.MIN_CREDIT_POINTS,
  };
}
