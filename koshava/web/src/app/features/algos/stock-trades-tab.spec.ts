import { stockResults, stockTrade } from '../../../testing/fixtures';
import { render, text } from '../../../testing/render';
import { StockTradesTab, exitLabel } from './stock-trades-tab';

describe('StockTradesTab', () => {
  it('lists each entry and exit signal with the result', () => {
    const { el } = render(StockTradesTab, { results: stockResults() });
    const rows = el.querySelectorAll('tbody tr');
    expect(rows.length).toBe(4);
    const t = text(el);
    expect(t).toContain('Entry signal');
    expect(t).toContain('Exit signal');
    expect(text(rows[0] as HTMLElement)).toContain('open');
    expect(text(rows[0] as HTMLElement)).toContain('Still held');
    expect(text(rows[1] as HTMLElement)).toContain('1 Jun 2026 · ₹3,400');
    expect(text(rows[1] as HTMLElement)).toContain('Out of top 40');
    expect(text(rows[1] as HTMLElement)).toContain('+8.6%');
    expect(text(rows[2] as HTMLElement)).toContain('−₹9,000');
    expect(rows[2].querySelector('.neg')).not.toBeNull();
    expect(rows[1].querySelector('[title]')!.getAttribute('title')).toContain('rank 3');
    expect(el.querySelector('.p-paginator')).toBeNull();
  });

  it('pages long lists', () => {
    const many = Array.from({ length: 60 }, (_, i) => stockTrade({ symbol: `S${i}` }));
    const { el } = render(StockTradesTab, { results: stockResults({ trades: many }) });
    expect(el.querySelector('.p-paginator')).not.toBeNull();
    expect(el.querySelectorAll('tbody tr').length).toBe(50);
  });

  it('names every exit reason', () => {
    expect(exitLabel(stockTrade({ exit: null }))).toBe('Still held');
    expect(exitLabel(stockTrade({ reason: 'Nifty is below its 200-day average' }))).toBe('Market below 200-day');
    expect(exitLabel(stockTrade())).toBe('Out of top 40');
    expect(exitLabel(stockTrade({ reason: 'held 110 trading days' }))).toBe('6-month limit');
  });
});
