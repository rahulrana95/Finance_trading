import { decision } from '../../../testing/fixtures';
import { fixedClock } from '../../../testing/clock';
import { render, text } from '../../../testing/render';
import { Action, Freshness } from '../../core/contract';
import { TodayCard } from './today-card';

describe('TodayCard', () => {
  const show = (extra = {}) => render(TodayCard, { decision: decision(extra) }, [fixedClock()]);

  it('shows a no-entry day with the would-be strikes and timing', () => {
    const { el } = show();
    const t = text(el);
    expect(t).toContain('No entry today');
    expect(t).toContain('Would be');
    expect(t).toContain('1 · Buy NIFTY 29 DEC 24850 PE');
    expect(t).toContain('2 · Sell NIFTY 29 DEC 25050 PE');
    expect(t).toContain('2 min ago');
    expect(t).toContain('Next check now');
    expect(t).toContain('25,313.25');
    expect(t).toContain('29 Dec · 7 days');
    expect(t).toContain('Watch:');
    expect(el.querySelector('.stale')).toBeNull();
  });

  it('highlights an entry and emits when the ticket is asked for', () => {
    const { el, c } = show({ action: Action.ENTER });
    let opened = 0;
    c.openTicket.subscribe(() => opened++);
    expect(el.querySelector('.today')!.classList.contains('enter')).toBe(true);
    expect(text(el)).toContain('Place');
    const btn = el.querySelector<HTMLButtonElement>('.ticket')!;
    expect(btn.classList.contains('primary')).toBe(true);
    btn.click();
    expect(opened).toBe(1);
  });

  it('warns about old data but not for an error', () => {
    expect(show({ freshness: Freshness.STALE }).el.querySelector('.stale')).not.toBeNull();
    expect(show({ freshness: Freshness.STALE, action: Action.ERROR }).el.querySelector('.stale')).toBeNull();
  });

  it('copes with missing strikes, close, expiry and days', () => {
    const { el } = show({ legs: [], watch: [], close: null, expiry: null, daysToExpiry: null });
    const t = text(el);
    expect(t).toContain('No strikes');
    expect(t).not.toContain('Nifty close');
    expect(t).not.toContain('Expiry');
    expect(t).not.toContain('Watch:');
  });

  it('shows days only when known', () => {
    const { el } = show({ daysToExpiry: null });
    expect(text(el)).toContain('Expiry 29 Dec');
    expect(text(el)).not.toContain('7 days');
  });
});
