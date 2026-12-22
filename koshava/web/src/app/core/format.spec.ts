import { ago, clock, day, lakhs, percent, points, rupees, until } from './format';

const at = (iso: string) => new Date(iso);

describe('format', () => {
  it('formats rupees the Indian way, with optional sign', () => {
    expect(rupees(150473)).toBe('₹1,50,473');
    expect(rupees(-553846)).toBe('−₹5,53,846');
    expect(rupees(150473, true)).toBe('+₹1,50,473');
    expect(rupees(-1, true)).toBe('−₹1');
    expect(rupees(0, true)).toBe('₹0');
  });

  it('formats lakhs with 2 decimals, 1 above a crore', () => {
    expect(lakhs(553846)).toBe('₹5.54 L');
    expect(lakhs(-553846, true)).toBe('−₹5.54 L');
    expect(lakhs(13400000, true)).toBe('+₹134.0 L');
    expect(lakhs(-100)).toBe('−₹0.00 L');
  });

  it('formats points and percent', () => {
    expect(points(25313.25)).toBe('25,313.25');
    expect(percent(21.78)).toBe('+21.8%');
    expect(percent(-3.21)).toBe('−3.2%');
    expect(percent(0)).toBe('0.0%');
    expect(percent(-5, false)).toBe('5.0%');
  });

  it('formats dates and times in IST', () => {
    expect(day('2026-11-02')).toBe('2 Nov 2026');
    expect(day('2026-12-29', false)).toBe('29 Dec');
    expect(day('2026-12-22T09:50:00Z')).toBe('22 Dec 2026');
    expect(clock(at('2026-12-22T09:50:00Z'))).toBe('15:20');
  });

  it('says how long ago', () => {
    const now = at('2026-12-22T10:00:00Z');
    expect(ago(at('2026-12-22T09:59:30Z'), now)).toBe('just now');
    expect(ago(at('2026-12-22T09:58:00Z'), now)).toBe('2 min ago');
    expect(ago(at('2026-12-22T08:00:00Z'), now)).toBe('2 h ago');
    expect(ago(at('2026-12-22T08:55:00Z'), now)).toBe('1 h 5 min ago');
    expect(ago(at('2026-12-22T11:00:00Z'), now)).toBe('just now');
  });

  it('says how long until', () => {
    const now = at('2026-12-22T10:00:00Z');
    expect(until(at('2026-12-22T10:02:10Z'), now)).toBe('in 3 min');
    expect(until(at('2026-12-22T09:00:00Z'), now)).toBe('now');
    expect(until(at('2026-12-23T09:30:00Z'), now)).toBe('in 23 h 30 min');
  });
});
