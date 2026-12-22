import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { TableModule } from 'primeng/table';

import { Results } from '../../core/api.types';
import { day, lakhs, points, rupees } from '../../core/format';
import { couldLose, newestFirst, unitsFor } from './insights';

@Component({
  selector: 'k-trades-tab',
  imports: [TableModule],
  template: `
    <p-table [value]="rows()" [scrollable]="true" scrollHeight="flex" size="small" [rowTrackBy]="track" styleClass="trades">
      <ng-template #header>
        <tr>
          <th>Entry</th>
          <th>Side</th>
          <th>Sell / buy</th>
          <th class="r">Credit</th>
          <th class="r">Nifty at expiry</th>
          <th class="r">Result</th>
          <th class="r">Could lose</th>
        </tr>
      </ng-template>
      <ng-template #body let-t>
        <tr>
          <td class="num">{{ fmt.day(t.entry) }}</td>
          <td>{{ t.side }}</td>
          <td class="num">{{ t.sell }} / {{ t.buy }}</td>
          <td class="num r">{{ fmt.points(t.credit) }}</td>
          <td class="num r">{{ fmt.points(t.spotAtExpiry) }}</td>
          <td class="num r" [class.pos]="t.rupees >= 0" [class.neg]="t.rupees < 0">{{ fmt.rupees(t.rupees, true) }}</td>
          <td class="num r muted">{{ fmt.lakhs(-t.couldLose) }}</td>
        </tr>
      </ng-template>
    </p-table>
  `,
  styles: `
    :host { display: flex; flex-direction: column; height: 100%; min-height: 320px; }
    .r { text-align: right; }
    :host ::ng-deep .trades { font-size: 13px; }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class TradesTab {
  readonly results = input.required<Results>();
  protected readonly fmt = { day, lakhs, points, rupees };
  protected readonly rows = computed(() => {
    const r = this.results();
    const units = unitsFor(r);
    return newestFirst(r.trades).map((t) => ({ ...t, couldLose: couldLose(t, units) }));
  });
  protected readonly track = (_: number, t: { entry: string; side: string }) => t.entry + t.side;
}
