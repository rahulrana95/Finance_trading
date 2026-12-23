/** Pure helpers that turn API answers into what the detail page shows. */
import { AlgoCard, AlgoDetail, Decision, Results, StockResults, Trade } from '../../core/api.types';
import { Action, AlgoKind, C, Freshness, Market, Stage } from '../../core/contract';
import { clock, day, lakhs, percent, points } from '../../core/format';
import { payoff } from '../../core/payoff';

export const STAGE_LABEL: Record<Stage, string> = {
  [Stage.PAPER_CANDIDATE]: 'Paper candidate',
  [Stage.RESEARCH]: 'Research',
};

export const HEADLINE: Record<Action, string> = {
  [Action.ENTER]: 'Enter today',
  [Action.NO_ENTRY]: 'No entry today',
  [Action.ERROR]: 'No answer, so no entry',
};

export type Level = 'go' | 'warn' | 'bad' | 'info';

export interface Alert {
  level: Level;
  text: string;
}

/** Stock algos: what the monthly check day means. */
export const STOCK_HEADLINE: Record<Action, string> = {
  [Action.ENTER]: 'Monthly check today',
  [Action.NO_ENTRY]: 'Hold until the monthly check',
  [Action.ERROR]: 'No answer, so no new buys',
};

export function alerts(d: Decision, market: Market | null, kind: AlgoKind = AlgoKind.OPTIONS): Alert[] {
  const out: Alert[] = [];
  if (d.action === Action.ERROR) {
    out.push({ level: 'bad', text: 'This algo did not answer. Treat it as no entry.' });
  }
  if (d.freshness === Freshness.STALE && d.action !== Action.ERROR) {
    out.push({ level: 'warn', text: 'Price data is old. No entry until it refreshes.' });
  }
  if (d.action === Action.ENTER && kind === AlgoKind.STOCKS) {
    out.push({
      level: 'go',
      text: 'Monthly check today. Match your holdings to the list with limit orders at tomorrow\'s open.',
    });
  } else if (d.action === Action.ENTER) {
    out.push({
      level: 'go',
      text: `Entry signal at ${clock(new Date(d.checkedAt))}. Place both legs by ${C.CHECK_END}, hedge first.`,
    });
  }
  for (const w of d.warnings) {
    out.push({ level: 'warn', text: w });
  }
  if (market === Market.CLOSED) {
    out.push({ level: 'info', text: 'Market is closed. This is the answer from the last check.' });
  }
  return out;
}

export interface Kpi {
  label: string;
  value: string;
  note: string;
  tone?: 'pos' | 'neg';
}

/** Units from the backtest file, else the default size. */
const unitsOf = (r: Results): number => r.units || C.DEFAULT_LOTS * C.LOT_SIZE;

export function averageCredit(trades: Trade[]): number {
  return trades.length ? trades.reduce((s, t) => s + t.credit, 0) / trades.length : 0;
}

export function isStockResults(r: Results | StockResults | null): r is StockResults {
  return (r as StockResults | null)?.kind === 'stocks';
}

/** Momentum Rider: yearly return, worst fall, hit rate, worst trade and how long trades last. */
export function stockKpis(r: StockResults): Kpi[] {
  const s = r.summary;
  const exits = Object.entries(s.exitReasons)
    .sort((a, b) => b[1] - a[1])
    .map(([why, n]) => `${n} ${why}`)
    .join(' · ');
  return [
    {
      label: 'Backtest',
      value: percent(s.cagrPct),
      note: `a year on ${lakhs(r.capital)} · ${s.losingYears} losing ${s.losingYears === 1 ? 'year' : 'years'}`,
      tone: s.cagrPct >= 0 ? 'pos' : 'neg',
    },
    { label: 'Worst fall', value: percent(s.maxDrawdownPct), note: 'whole account, peak to low', tone: 'neg' },
    {
      label: 'Trades won',
      value: `${s.won} of ${s.trades}`,
      note: `average ${percent(s.avgReturnPct)} a trade`,
    },
    {
      label: 'Worst trade',
      value: lakhs(s.worstTrade.rupees, true),
      note: `${s.worstTrade.symbol} · ${day(s.worstTrade.day)}`,
      tone: s.worstTrade.rupees < 0 ? 'neg' : 'pos',
    },
    { label: 'Average hold', value: `${s.avgDays} days`, note: exits },
  ];
}

/** Walk-forward first (when there is one), then the backtest, then the risk beside it. */
export function kpis(algo: AlgoDetail): Kpi[] {
  const out: Kpi[] = [];
  if (algo.walkForwardPct !== null) {
    out.push({
      label: 'Walk-forward',
      value: `≈${percent(algo.walkForwardPct)}`,
      note: 'a year, out of sample',
      tone: 'pos',
    });
  }
  const r = algo.results;
  if (!r) {
    return out;
  }
  if (isStockResults(r)) {
    return [...out, ...stockKpis(r)];
  }
  const s = r.summary;
  const credit = averageCredit(r.trades);
  const lots = Math.round(unitsOf(r) / C.LOT_SIZE);
  out.push(
    {
      label: 'Backtest',
      value: percent(s.avgRoiPct),
      note: `a year on ${lakhs(r.capital)} · ${s.losingYears} losing ${s.losingYears === 1 ? 'year' : 'years'}`,
      tone: s.avgRoiPct >= 0 ? 'pos' : 'neg',
    },
    { label: 'Trades won', value: `${s.won} of ${s.trades}`, note: `${percent((s.won / (s.trades || 1)) * 100, false)} of trades` },
    {
      label: 'Worst trade',
      value: lakhs(s.worstTrade.rupees, true),
      note: day(s.worstTrade.day),
      tone: s.worstTrade.rupees < 0 ? 'neg' : 'pos',
    },
    {
      label: 'Full loss, one trade',
      value: lakhs(-payoff(credit, lots).maxLoss, true),
      note: `${lots} lots, average credit ${points(credit)} pts`,
      tone: 'neg',
    },
  );
  return out;
}

/** The most one trade could have lost: spread width less the credit, times units. */
export function couldLose(t: Trade, units: number): number {
  return Math.max(0, Math.abs(t.sell - t.buy) - t.credit) * units;
}

export function unitsFor(r: Results): number {
  return unitsOf(r);
}

/** Newest trade first. */
export function newestFirst(trades: Trade[]): Trade[] {
  return [...trades].sort((a, b) => b.entry.localeCompare(a.entry));
}

export function listNote(card: AlgoCard): string {
  return card.today.freshness === Freshness.STALE && card.today.action !== Action.ERROR ? 'old data' : card.summary;
}
