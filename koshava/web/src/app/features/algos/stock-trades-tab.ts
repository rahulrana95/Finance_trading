import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { TableModule } from 'primeng/table';

import { StockResults, StockTrade } from '../../core/api.types';
import { day, percent, rupees } from '../../core/format';

export const PAGE_ROWS = 50;

/** Short label for why a trade ended (the full reason is in the row's tooltip). */
export function exitLabel(t: StockTrade): string {
  if (t.exit === null) {
    return 'Still held';
  }
  if (t.reason.includes('200-day')) {
    return 'Market below 200-day';
  }
  if (t.reason.includes('outside the top')) {
    return 'Out of top 40';
  }
  return '6-month limit';
}

/** Momentum Rider's backtest: every entry signal and exit signal, newest first. */
@Component({
  selector: 'k-stock-trades-tab',
  imports: [TableModule],
  template: `
    <p-table
      [value]="rows()"
      [scrollable]="true"
      scrollHeight="flex"
      size="small"
      [paginator]="rows().length > pageRows"
      [rows]="pageRows"
      [rowTrackBy]="track"
      styleClass="trades"
    >
      <ng-template #header>
        <tr>
          <th>Stock</th>
          <th>Entry signal</th>
          <th>Exit signal</th>
          <th class="r">Days</th>
          <th class="r">Return</th>
          <th class="r">Result</th>
        </tr>
      </ng-template>
      <ng-template #body let-t>
        <tr>
          <td><b>{{ t.symbol }}</b></td>
          <td class="num" [title]="t.signal">{{ t.entryDay }} · {{ t.entryPx }}</td>
          <td class="num" [title]="t.reason">{{ t.exitDay }} · {{ t.exitPx }} <span class="muted">{{ t.why }}</span></td>
          <td class="num r">{{ t.days }}</td>
          <td class="num r" [class.pos]="t.returnPct >= 0" [class.neg]="t.returnPct < 0">{{ t.ret }}</td>
          <td class="num r" [class.pos]="t.rupees >= 0" [class.neg]="t.rupees < 0">{{ t.result }}</td>
        </tr>
      </ng-template>
    </p-table>
  `,
  styles: `
    :host { display: flex; flex-direction: column; height: 100%; min-height: 320px; }
    .r { text-align: right; }
    td { white-space: nowrap; }
    :host ::ng-deep .trades { font-size: 13px; }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class StockTradesTab {
  readonly results = input.required<StockResults>();
  protected readonly pageRows = PAGE_ROWS;
  protected readonly rows = computed(() =>
    this.results().trades.map((t) => ({
      ...t,
      entryDay: day(t.entry),
      entryPx: rupees(t.entryPrice),
      exitDay: t.exit === null ? 'open' : day(t.exit),
      exitPx: rupees(t.exitPrice),
      why: exitLabel(t),
      ret: percent(t.returnPct),
      result: rupees(t.rupees, true),
    })),
  );
  protected readonly track = (_: number, t: StockTrade) => t.symbol + t.entry;
}
