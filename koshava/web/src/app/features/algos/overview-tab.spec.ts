import { detail, stockDetail, stockResults } from '../../../testing/fixtures';
import { render, text } from '../../../testing/render';
import { Stage } from '../../core/contract';
import { OverviewTab } from './overview-tab';

describe('OverviewTab', () => {
  it('shows the numbers and the year chart', () => {
    const { el } = render(OverviewTab, { algo: detail() });
    expect(el.querySelectorAll('.kpi').length).toBe(5);
    expect(el.querySelector('.kpi b')!.classList.contains('pos')).toBe(true);
    expect(el.querySelector('k-year-chart')).not.toBeNull();
    expect(text(el)).toContain('Return by year');
  });

  it('explains when there is no backtest', () => {
    const { el } = render(OverviewTab, { algo: detail({ results: null, walkForwardPct: null, stage: Stage.RESEARCH }) });
    expect(text(el)).toContain('No backtest yet');
    expect(text(el)).toContain('Research algo');
    expect(el.querySelector('k-year-chart')).toBeNull();
  });

  it('shows the stock backtest summary with its caveat', () => {
    const { el } = render(OverviewTab, { algo: stockDetail() });
    expect(text(el)).toContain('Backtest 2015–2026');
    expect(text(el)).toContain('backtest.py');
    expect(text(el)).toContain('Not a guarantee');
    expect(text(el)).not.toContain('No backtest yet');
  });

  it('shows the stock backtest numbers and its own note', () => {
    const { el } = render(OverviewTab, { algo: stockDetail({ results: stockResults() }) });
    expect(el.querySelectorAll('.kpi').length).toBe(5);
    expect(el.querySelector('k-year-chart')).not.toBeNull();
    expect(text(el)).toContain('live rules at each month-end');
  });
});
