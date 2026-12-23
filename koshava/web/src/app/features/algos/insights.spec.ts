import { card, decision, detail, results, trade, stockDetail, stockResults } from '../../../testing/fixtures';
import { Action, C, Freshness, Market, AlgoKind } from '../../core/contract';
import { alerts, averageCredit, couldLose, kpis, listNote, newestFirst, unitsFor } from './insights';

describe('insights', () => {
  describe('alerts', () => {
    it('is quiet on a normal no-entry day with the market open', () => {
      expect(alerts(decision(), Market.OPEN)).toEqual([]);
    });

    it('announces an entry with the time and the deadline', () => {
      const [a] = alerts(decision({ action: Action.ENTER }), Market.OPEN);
      expect(a.level).toBe('go');
      expect(a.text).toContain('15:18');
      expect(a.text).toContain(C.CHECK_END);
    });

    it('warns on old data, passes warnings through, and notes a closed market', () => {
      const out = alerts(decision({ freshness: Freshness.STALE, warnings: ['Budget day'] }), Market.CLOSED);
      expect(out.map((a) => a.level)).toEqual(['warn', 'warn', 'info']);
      expect(out[1].text).toBe('Budget day');
    });

    it('tells a stock algo to match its holdings on the monthly check, not to place legs', () => {
      const [a] = alerts(decision({ action: Action.ENTER }), Market.OPEN, AlgoKind.STOCKS);
      expect(a.level).toBe('go');
      expect(a.text).toContain('Monthly check today');
      expect(a.text).not.toContain('hedge');
    });

    it('shows one clear message for an error, not a stale warning too', () => {
      const out = alerts(decision({ action: Action.ERROR, freshness: Freshness.STALE }), null);
      expect(out).toEqual([{ level: 'bad', text: expect.stringContaining('no entry') }]);
    });
  });

  describe('stock kpis', () => {
    it('shows the yearly return, worst fall, hit rate, worst trade and hold time', () => {
      const k = kpis(stockDetail({ results: stockResults() }));
      expect(k.map((x) => x.label)).toEqual(['Backtest', 'Worst fall', 'Trades won', 'Worst trade', 'Average hold']);
      expect(k[0].value).toBe('+13.9%');
      expect(k[0].note).toContain('1 losing year');
      expect(k[1].value).toBe('−10.0%');
      expect(k[2].value).toBe('2 of 3');
      expect(k[3].note).toContain('COCHINSHIP');
      expect(k[3].tone).toBe('neg');
      expect(k[4].note).toBe('2 out of top 40 · 1 market below 200-day');
    });

    it('handles plural losing years, a losing backtest and a winning worst trade', () => {
      const r = stockResults();
      const k = kpis(
        stockDetail({
          results: { ...r, summary: { ...r.summary, cagrPct: -2, losingYears: 3, worstTrade: { ...r.summary.worstTrade, rupees: 10 } } },
        }),
      );
      expect(k[0].tone).toBe('neg');
      expect(k[0].note).toContain('3 losing years');
      expect(k[3].tone).toBe('pos');
    });
  });

  describe('kpis', () => {
    it('puts walk-forward first, then backtest and risk', () => {
      const k = kpis(detail());
      expect(k.map((x) => x.label)).toEqual(['Walk-forward', 'Backtest', 'Trades won', 'Worst trade', 'Full loss, one trade']);
      expect(k[0].value).toBe('≈+7.6%');
      expect(k[1].note).toContain('1 losing year');
      expect(k[2].value).toBe('13 of 15');
      expect(k[3].tone).toBe('neg');
      expect(k[4].note).toContain('115 lots');
    });

    it('handles no walk-forward, no backtest, losses and plural years', () => {
      expect(kpis(detail({ walkForwardPct: null, results: null }))).toEqual([]);
      expect(kpis(detail({ results: null })).length).toBe(1);
      const r = results();
      const bad = results({
        units: 0,
        summary: { ...r.summary, avgRoiPct: -2, losingYears: 2, trades: 0, won: 0, worstTrade: { day: '2025-01-01', rupees: 500 } },
        trades: [],
      });
      const k = kpis(detail({ walkForwardPct: null, results: bad }));
      expect(k[0].tone).toBe('neg');
      expect(k[0].note).toContain('2 losing years');
      expect(k[1].note).toBe('0.0% of trades');
      expect(k[2].tone).toBe('pos');
      expect(k[3].note).toContain(`${C.DEFAULT_LOTS} lots`);
    });
  });

  it('averages credit, guards an empty list', () => {
    expect(averageCredit([trade({ credit: 10 }), trade({ credit: 20 })])).toBe(15);
    expect(averageCredit([])).toBe(0);
  });

  it('works out what each trade could lose', () => {
    expect(couldLose(trade({ sell: 23200, buy: 23000, credit: 20 }), 100)).toBe(18000);
    expect(couldLose(trade({ sell: 23200, buy: 23000, credit: 250 }), 100)).toBe(0);
    expect(unitsFor(results())).toBe(7475);
  });

  it('orders trades newest first without changing the input', () => {
    const input = [trade({ entry: '2024-01-01' }), trade({ entry: '2026-01-01' })];
    expect(newestFirst(input).map((t) => t.entry)).toEqual(['2026-01-01', '2024-01-01']);
    expect(input[0].entry).toBe('2024-01-01');
  });

  it('shows "old data" in the list for stale answers', () => {
    expect(listNote(card())).toBe(card().summary);
    expect(listNote(card({ today: decision({ freshness: Freshness.STALE }) }))).toBe('old data');
    expect(listNote(card({ today: decision({ freshness: Freshness.STALE, action: Action.ERROR }) }))).toBe(card().summary);
  });
});
