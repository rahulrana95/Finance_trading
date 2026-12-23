import { ChangeDetectionStrategy, Component, computed, inject, input } from '@angular/core';

import { Decision } from '../../core/api.types';
import { ClockService } from '../../core/clock.service';
import { Action, Freshness } from '../../core/contract';
import { ago, day, percent, points, rupees } from '../../core/format';
import { ActionChip } from '../../shared/action-chip';
import { STOCK_HEADLINE } from './insights';

/** A stock algo's answer: the list to hold, why, and when the next monthly check is. */
@Component({
  selector: 'k-stock-card',
  imports: [ActionChip],
  template: `
    <section class="stocks card" [class.enter]="isEnter()" aria-labelledby="stocks-h">
      <div class="head">
        <k-action-chip [action]="decision().action" />
        <h2 id="stocks-h">{{ headline() }}</h2>
      </div>
      <ul class="reasons">
        @for (r of decision().reasons; track $index) {
          <li>{{ r }}</li>
        }
      </ul>
      @for (w of decision().watch; track $index) {
        <p class="watch muted">{{ w }}</p>
      }
      @for (w of decision().warnings; track $index) {
        <p class="warn" role="alert">{{ w }}</p>
      }

      <dl class="meta">
        <div><dt>Checked</dt><dd>{{ checked() }}</dd></div>
        @if (decision().nextCheck) {
          <div><dt>Next monthly check</dt><dd class="num">{{ nextCheck() }}</dd></div>
        }
        @if (decision().close !== null) {
          <div><dt>Nifty close</dt><dd class="num">{{ close() }}</dd></div>
        }
      </dl>

      @if (rows().length) {
        <div class="scroll">
          <table>
            <caption class="muted">The {{ rows().length }} stocks to hold (half the capital; the rest in a liquid fund)</caption>
            <thead>
              <tr><th>#</th><th>Stock</th><th class="ind">Industry</th><th>6-month move</th><th>Price</th><th>Shares</th></tr>
            </thead>
            <tbody>
              @for (s of rows(); track s.symbol) {
                <tr>
                  <td class="num">{{ s.rank }}</td>
                  <td><b>{{ s.symbol }}</b></td>
                  <td class="ind muted">{{ s.industry }}</td>
                  <td class="num pos">{{ s.move }}</td>
                  <td class="num">{{ s.price }}</td>
                  <td class="num">{{ s.shares }}</td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      } @else {
        <p class="none muted">No stocks to hold now.</p>
      }

      @if (stale()) {
        <p class="stale" role="alert">Price data is old. No new buys until it refreshes.</p>
      }
    </section>
  `,
  styles: `
    .stocks { display: grid; gap: 10px; padding: 18px 20px; }
    .stocks.enter { box-shadow: inset 3px 0 0 var(--k-ink); }
    .head { display: flex; align-items: center; gap: 10px; }
    h2 { margin: 0; font-size: 19px; letter-spacing: -0.02em; }
    .reasons { margin: 0; padding-left: 18px; color: var(--k-ink2); font-size: 14px; line-height: 1.5; }
    .watch, .warn, .none { margin: 0; font-size: 13px; line-height: 1.45; }
    .warn { color: var(--k-neg); font-weight: 600; }
    .meta { margin: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; font-size: 13px; }
    .meta div { display: flex; justify-content: space-between; gap: 8px; border-bottom: 1px dashed var(--k-line2); padding-bottom: 6px; }
    dt { color: var(--k-muted); }
    dd { margin: 0; font-weight: 600; text-align: right; }
    .scroll { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    caption { text-align: left; font-size: 12px; padding-bottom: 6px; }
    th { text-align: left; font-weight: 600; color: var(--k-muted); font-size: 12px; padding: 6px 8px; border-bottom: 1px solid var(--k-line); }
    td { padding: 6px 8px; border-bottom: 1px solid var(--k-line2); white-space: nowrap; }
    .pos { color: var(--k-pos); }
    .stale { margin: 0; padding: 8px 12px; border-radius: 8px; color: var(--k-neg); border: 1px solid currentColor; font-size: 13px; font-weight: 600; }
    @media (max-width: 640px) {
      .stocks { padding: 16px; }
      .ind { display: none; }
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class StockCard {
  private readonly clock = inject(ClockService);
  readonly decision = input.required<Decision>();

  protected readonly isEnter = computed(() => this.decision().action === Action.ENTER);
  protected readonly headline = computed(() => STOCK_HEADLINE[this.decision().action]);
  protected readonly stale = computed(
    () => this.decision().freshness === Freshness.STALE && this.decision().action !== Action.ERROR,
  );
  protected readonly checked = computed(() => ago(new Date(this.decision().checkedAt), this.clock.now()));
  /** Shown only when known. */
  protected readonly nextCheck = computed(() => day(this.decision().nextCheck as string));
  protected readonly close = computed(() => points(this.decision().close as number));
  protected readonly rows = computed(() =>
    this.decision().stocks.map((s) => ({
      ...s,
      move: percent(s.momentumPct),
      price: rupees(s.price),
    })),
  );
}
