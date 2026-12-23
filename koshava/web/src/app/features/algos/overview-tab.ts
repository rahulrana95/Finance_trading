import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { AlgoDetail } from '../../core/api.types';
import { YearChart } from '../../shared/year-chart';
import { AlgoKind } from '../../core/contract';
import { STAGE_LABEL, kpis } from './insights';

@Component({
  selector: 'k-overview-tab',
  imports: [YearChart],
  template: `
    <div class="kpis">
      @for (k of kpis(); track k.label) {
        <div class="kpi">
          <span class="lbl">{{ k.label }}</span>
          <b class="num" [class.pos]="k.tone === 'pos'" [class.neg]="k.tone === 'neg'">{{ k.value }}</b>
          <span class="note">{{ k.note }}</span>
        </div>
      }
    </div>
    @if (algo().results; as r) {
      <h3>Return by year</h3>
      <k-year-chart [years]="r.summary.years" />
      @if (isStocks()) {
        <p class="fine muted">
          Every entry and exit came from the live rules at each month-end, filled at the next open with all costs.
          Tested on today's Nifty 500 list, so stocks that fell out are missing: expect less. Not a guarantee.
        </p>
      } @else {
        <p class="fine muted">
          Backtest on daily Nifty data with all costs. Results came from the past and can be beaten by a bad week; the
          worst trade is shown above.
        </p>
      }
    } @else if (isStocks()) {
      <div class="empty">
        <h3>Backtest 2015–2026</h3>
        <p class="muted">
          Run backtest.py in the algo's folder to see every entry and exit. Tested on today's Nifty 500 list, so
          stocks that fell out are missing: expect less, with losing months. Not a guarantee.
        </p>
      </div>
    } @else {
      <div class="empty">
        <h3>No backtest yet</h3>
        <p class="muted">{{ stage() }} algo. Follow it on paper; results appear here once it has been tested.</p>
      </div>
    }
  `,
  styles: `
    .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
    .kpi { display: grid; gap: 3px; padding: 12px 14px; border: 1px solid var(--k-line2); border-radius: 10px; background: var(--k-card); min-width: 0; }
    .lbl { font-size: 12px; color: var(--k-muted); }
    .kpi b { font-size: 20px; letter-spacing: -0.02em; }
    .note { font-size: 12px; color: var(--k-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    h3 { font-size: 14px; margin: 20px 0 8px; }
    .fine { font-size: 12px; margin: 8px 0 0; }
    .empty { margin-top: 16px; padding: 28px; text-align: center; border: 1px dashed var(--k-line); border-radius: 12px; }
    .empty h3 { margin-top: 0; }
    .empty p { margin: 0; }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class OverviewTab {
  readonly algo = input.required<AlgoDetail>();
  protected readonly kpis = computed(() => kpis(this.algo()));
  protected readonly stage = computed(() => STAGE_LABEL[this.algo().stage]);
  protected readonly isStocks = computed(() => this.algo().kind === AlgoKind.STOCKS);
}
