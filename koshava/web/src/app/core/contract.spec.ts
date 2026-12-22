import contract from '../../../../contract/enums.json';
import { C, CONTRACT, ENUMS } from './contract';

describe('contract', () => {
  it('has the same enums as koshava/contract/enums.json', () => {
    expect(Object.keys(ENUMS).sort()).toEqual(Object.keys(contract.enums).sort());
    for (const [name, values] of Object.entries(ENUMS)) {
      const fromFile = (contract.enums as Record<string, Record<string, string>>)[name];
      expect(values, name).toEqual(fromFile);
    }
  });

  it('reads every constant from the file', () => {
    expect(C).toBe(contract.constants);
    expect(CONTRACT).toBe(contract);
  });

  it('keeps the safety numbers sane', () => {
    expect(C.MIN_CREDIT_POINTS).toBeGreaterThan(0);
    expect(C.SPREAD_WIDTH_POINTS).toBeGreaterThan(C.MIN_CREDIT_POINTS);
    expect(C.SESSION_IDLE_DAYS).toBeLessThanOrEqual(C.SESSION_HARD_LIMIT_DAYS);
    expect(C.CHECK_START < C.CHECK_END).toBe(true);
  });
});
