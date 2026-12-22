import { Decision, Leg } from './api.types';

const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];

/** 'NIFTY 29 DEC 25250 PE': the contract name as brokers list it. */
export function contractName(leg: Leg, expiry: string | null): string {
  if (!expiry) {
    return `NIFTY ${leg.strike} ${leg.option}`;
  }
  const [, m, d] = expiry.split('-').map(Number);
  return `NIFTY ${d} ${MONTHS[m - 1]} ${leg.strike} ${leg.option}`;
}

/** Width of the spread in points (0 when the legs are missing). */
export function width(decision: Decision): number {
  const [a, b] = decision.legs;
  return a && b ? Math.abs(a.strike - b.strike) : 0;
}
