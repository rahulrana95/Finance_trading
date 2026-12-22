import { ChangeDetectionStrategy, Component, computed, inject, input, model, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Dialog } from 'primeng/dialog';
import { InputNumber } from 'primeng/inputnumber';
import { Slider } from 'primeng/slider';

import { Decision } from '../../core/api.types';
import { ClockService } from '../../core/clock.service';
import { Action, C, Freshness } from '../../core/contract';
import { lakhs, percent, rupees } from '../../core/format';
import { contractName, width } from '../../core/legs';
import { payoff } from '../../core/payoff';
import { inWindow } from '../../core/schedule';
import { CopyButton } from '../../shared/copy-button';

export interface Check {
  ok: boolean;
  text: string;
}

/** Ticket for placing the trade by hand at the broker. Size can only go down from the default. */
@Component({
  selector: 'k-entry-ticket',
  imports: [FormsModule, Dialog, InputNumber, Slider, CopyButton],
  templateUrl: './entry-ticket.html',
  styleUrl: './entry-ticket.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class EntryTicket {
  private readonly clock = inject(ClockService);
  readonly decision = input.required<Decision>();
  readonly algoName = input.required<string>();
  readonly visible = model(false);

  protected readonly C = C;
  protected readonly lots = signal<number>(C.DEFAULT_LOTS);
  protected readonly credit = signal<number | null>(null);
  protected readonly fmt = { rupees, lakhs, percent };

  protected readonly width = computed(() => width(this.decision()) || C.SPREAD_WIDTH_POINTS);
  protected readonly legs = computed(() =>
    this.decision().legs.map((l, i) => ({
      step: i + 1,
      verb: l.side === 'buy' ? 'Buy (hedge)' : 'Sell',
      name: contractName(l, this.decision().expiry),
    })),
  );
  protected readonly result = computed(() => payoff(this.credit() ?? 0, this.lots(), this.width()));

  protected readonly checks = computed<Check[]>(() => {
    const d = this.decision();
    const credit = this.credit();
    return [
      { ok: d.action === Action.ENTER, text: 'The algo says enter today' },
      { ok: d.freshness === Freshness.FRESH, text: 'Price data is fresh' },
      { ok: inWindow(this.clock.now()), text: `Inside ${C.CHECK_START}–${C.CHECK_END} IST` },
      {
        ok: credit !== null && this.result().passesCredit,
        text: `Credit is at least ${C.MIN_CREDIT_POINTS} points`,
      },
    ];
  });

  protected readonly verdict = computed(() => {
    const failed = this.checks().find((c) => !c.ok);
    return failed ? `Do not enter: ${failed.text.toLowerCase()} is not true.` : 'All checks pass. Place both legs at your broker, hedge first.';
  });
  protected readonly allOk = computed(() => this.checks().every((c) => c.ok));

  setLots(value: number | null): void {
    const n = Math.round(value ?? 1);
    this.lots.set(Math.min(C.DEFAULT_LOTS, Math.max(1, n)));
  }
}
