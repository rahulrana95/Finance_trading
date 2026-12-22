import { inWindow, ist, nextCheck, windowEnd } from './schedule';

/** An IST wall-clock time as a Date (IST = UTC+5:30). */
const istAt = (isoLocal: string) => new Date(`${isoLocal}+05:30`);

describe('schedule', () => {
  it('reads IST minute and weekday', () => {
    const r = ist(istAt('2026-12-22T15:20:30'));
    expect(r.minute).toBe(15 * 60 + 20);
    expect(r.weekday).toBe(2);
    expect(new Date(r.dayStartMs).toISOString()).toBe(istAt('2026-12-22T00:00:00').toISOString());
  });

  it('next check is the first check before the window opens', () => {
    expect(nextCheck(istAt('2026-12-22T10:00:00'))).toEqual(istAt('2026-12-22T15:00:00'));
  });

  it('next check rounds up to the 5-minute step inside the window', () => {
    expect(nextCheck(istAt('2026-12-22T15:02:00'))).toEqual(istAt('2026-12-22T15:05:00'));
    expect(nextCheck(istAt('2026-12-22T15:05:00'))).toEqual(istAt('2026-12-22T15:05:00'));
    expect(nextCheck(istAt('2026-12-22T15:25:00'))).toEqual(istAt('2026-12-22T15:25:00'));
  });

  it('after the last check it moves to the next weekday', () => {
    expect(nextCheck(istAt('2026-12-22T15:26:00'))).toEqual(istAt('2026-12-23T15:00:00'));
    expect(nextCheck(istAt('2026-12-22T15:21:00'))).toEqual(istAt('2026-12-22T15:25:00'));
  });

  it('skips weekends', () => {
    expect(nextCheck(istAt('2026-12-25T16:00:00'))).toEqual(istAt('2026-12-28T15:00:00'));
    expect(nextCheck(istAt('2026-12-26T11:00:00'))).toEqual(istAt('2026-12-28T15:00:00'));
    expect(nextCheck(istAt('2026-12-27T11:00:00'))).toEqual(istAt('2026-12-28T15:00:00'));
  });

  it('knows the entry window edges', () => {
    expect(inWindow(istAt('2026-12-22T14:59:59'))).toBe(false);
    expect(inWindow(istAt('2026-12-22T15:00:00'))).toBe(true);
    expect(inWindow(istAt('2026-12-22T15:25:59'))).toBe(true);
    expect(inWindow(istAt('2026-12-22T15:26:00'))).toBe(false);
    expect(inWindow(istAt('2026-12-26T15:10:00'))).toBe(false);
    expect(windowEnd(istAt('2026-12-22T09:00:00'))).toEqual(istAt('2026-12-22T15:25:00'));
  });
});
