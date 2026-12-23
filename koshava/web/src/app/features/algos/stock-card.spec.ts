import { stockDecision } from '../../../testing/fixtures';
import { fixedClock } from '../../../testing/clock';
import { render, text } from '../../../testing/render';
import { Action, Freshness } from '../../core/contract';
import { StockCard } from './stock-card';

describe('StockCard', () => {
  const show = (extra = {}) => render(StockCard, { decision: stockDecision(extra) }, [fixedClock()]);

  it('shows the monthly check with the list to hold', () => {
    const { el } = show();
    const t = text(el);
    expect(t).toContain('Monthly check today');
    expect(el.querySelector('.stocks')!.classList.contains('enter')).toBe(true);
    expect(el.querySelectorAll('tbody tr').length).toBe(2);
    expect(t).toContain('ATHERENERG');
    expect(t).toContain('+106.0%');
    expect(t).toContain('₹2,145');
    expect(t).toContain('The 2 stocks to hold');
    expect(t).toContain('Next monthly check');
    expect(t).toContain('31 Dec 2026');
    expect(t).toContain('25,458.05');
    expect(t).toContain('2 min ago');
    expect(el.querySelector('.stale')).toBeNull();
  });

  it('between checks says hold, and shows watch lines and warnings', () => {
    const { el } = show({
      action: Action.NO_ENTRY,
      watch: ['Next monthly check: 2026-12-31 after the close.'],
      warnings: ['Market below its 200-day average: sell all stocks at the monthly check.'],
      stocks: [],
    });
    const t = text(el);
    expect(t).toContain('Hold until the monthly check');
    expect(t).toContain('Next monthly check: 2026-12-31');
    expect(el.querySelector('.warn')).not.toBeNull();
    expect(t).toContain('No stocks to hold now.');
    expect(el.querySelector('table')).toBeNull();
  });

  it('copes with no close and no next check, and warns on old data but not for an error', () => {
    const { el } = show({ close: null, nextCheck: null });
    expect(text(el)).not.toContain('Nifty close');
    expect(text(el)).not.toContain('Next monthly check');
    expect(show({ freshness: Freshness.STALE }).el.querySelector('.stale')).not.toBeNull();
    const err = show({ freshness: Freshness.STALE, action: Action.ERROR });
    expect(err.el.querySelector('.stale')).toBeNull();
    expect(text(err.el)).toContain('No answer, so no new buys');
  });
});
