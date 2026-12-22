import { ChangeDetectionStrategy, Component, computed, inject, input, output } from '@angular/core';

import { Decision } from '../../core/api.types';
import { ClockService } from '../../core/clock.service';
import { Action, C, Freshness } from '../../core/contract';
import { ago, day, points, until } from '../../core/format';
import { contractName } from '../../core/legs';
import { nextCheck } from '../../core/schedule';
import { ActionChip } from '../../shared/action-chip';
import { HEADLINE } from './insights';

/** Today's answer: what to do, which strikes, when it was checked and when it checks next. */
@Component({
  selector: 'k-today-card',
  imports: [ActionChip],
  template: `
    <section class="today card" [class.enter]="isEnter()" aria-labelledby="today-h">
      <div class="what">
        <div class="head">
          <k-action-chip [action]="decision().action" />
          <h2 id="today-h">{{ headline() }}</h2>
        </div>
        <ul class="reasons">
          @for (r of decision().reasons; track $index) {
            <li>{{ r }}</li>
          }
        </ul>
        @if (decision().watch.length) {
          <p class="watch muted"><b>Watch:</b> {{ decision().watch[0] }}</p>
        }
      </div>

      <div class="legs" aria-label="Strikes">
        <span class="lbl muted">{{ isEnter() ? 'Place' : 'Would be' }}</span>
        @for (l of legs(); track l.name) {
          <div class="leg"><span class="muted">{{ l.verb }}</span><b class="num">{{ l.name }}</b></div>
        } @empty {
          <div class="leg muted">No strikes</div>
        }
        <button type="button" class="ticket" (click)="openTicket.emit()" [class.primary]="isEnter()">
          Entry ticket
        </button>
      </div>

      <dl class="meta">
        <div><dt>Checked</dt><dd>{{ checked() }}</dd></div>
        <div><dt>Next check</dt><dd>{{ next() }}</dd></div>
        @if (decision().close !== null) {
          <div><dt>Nifty close</dt><dd class="num">{{ close() }}</dd></div>
        }
        @if (decision().expiry) {
          <div><dt>Expiry</dt><dd class="num">{{ expiry() }}</dd></div>
        }
      </dl>

      @if (stale()) {
        <p class="stale" role="alert">Price data is old. No entry until it refreshes.</p>
      }
    </section>
  `,
  styleUrl: './today-card.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class TodayCard {
  private readonly clock = inject(ClockService);
  readonly decision = input.required<Decision>();
  readonly openTicket = output();

  protected readonly isEnter = computed(() => this.decision().action === Action.ENTER);
  protected readonly headline = computed(() => HEADLINE[this.decision().action]);
  protected readonly stale = computed(
    () => this.decision().freshness === Freshness.STALE && this.decision().action !== Action.ERROR,
  );
  protected readonly legs = computed(() =>
    this.decision().legs.map((l) => ({
      verb: l.side === 'buy' ? '1 · Buy' : '2 · Sell',
      name: contractName(l, this.decision().expiry),
    })),
  );
  protected readonly checked = computed(() => ago(new Date(this.decision().checkedAt), this.clock.now()));
  protected readonly next = computed(() => {
    const now = this.clock.now();
    return until(nextCheck(now), now);
  });
  /** Shown only when close is known. */
  protected readonly close = computed(() => points(this.decision().close as number));
  protected readonly expiry = computed(() => {
    const d = this.decision();
    const days = d.daysToExpiry === null ? '' : ` · ${d.daysToExpiry} days`;
    return `${day(d.expiry as string, false)}${days}`;
  });
  protected readonly C = C;
}
