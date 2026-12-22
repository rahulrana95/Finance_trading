import { decision } from '../../testing/fixtures';
import { OptionType, Side } from './contract';
import { contractName, width } from './legs';

describe('legs', () => {
  const leg = { side: Side.SELL, strike: 25050, option: OptionType.PUT };

  it('names a contract the way brokers list it', () => {
    expect(contractName(leg, '2026-12-29')).toBe('NIFTY 29 DEC 25050 PE');
    expect(contractName({ ...leg, option: OptionType.CALL }, '2027-01-05')).toBe('NIFTY 5 JAN 25050 CE');
    expect(contractName(leg, null)).toBe('NIFTY 25050 PE');
  });

  it('measures the spread width', () => {
    expect(width(decision())).toBe(200);
    expect(width(decision({ legs: [] }))).toBe(0);
    expect(width(decision({ legs: [leg] }))).toBe(0);
  });
});
