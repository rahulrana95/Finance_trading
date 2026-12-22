import { C } from './contract';
import { payoff } from './payoff';

describe('payoff', () => {
  it('works out best and worst case for the default size', () => {
    const p = payoff(14.5, C.DEFAULT_LOTS);
    const units = C.DEFAULT_LOTS * C.LOT_SIZE;
    expect(p.units).toBe(units);
    expect(p.maxProfit).toBeCloseTo(14.5 * units);
    expect(p.maxLoss).toBeCloseTo((C.SPREAD_WIDTH_POINTS - 14.5) * units);
    expect(p.lossPctOfCapital).toBeCloseTo((p.maxLoss / C.CAPITAL_RUPEES) * 100);
    expect(p.passesCredit).toBe(true);
  });

  it('flags a credit just under the minimum and passes one exactly at it', () => {
    expect(payoff(C.MIN_CREDIT_POINTS - 0.05, 1).passesCredit).toBe(false);
    expect(payoff(C.MIN_CREDIT_POINTS, 1).passesCredit).toBe(true);
  });

  it('never goes negative on bad input', () => {
    for (const bad of [Number.NaN, -5, Number.POSITIVE_INFINITY]) {
      const p = payoff(bad, 1);
      expect(p.maxProfit).toBe(0);
      expect(p.passesCredit).toBe(false);
    }
    expect(payoff(10, -2).units).toBe(0);
    expect(payoff(10, 2.9).units).toBe(2 * C.LOT_SIZE);
  });

  it('caps profit at the width and loss at zero for a credit above the width', () => {
    const p = payoff(250, 1, 200, 10);
    expect(p.maxProfit).toBe(2000);
    expect(p.maxLoss).toBe(0);
  });
});
