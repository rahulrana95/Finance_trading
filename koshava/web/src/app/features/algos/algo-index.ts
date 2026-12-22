import { DOCUMENT } from '@angular/common';
import { ChangeDetectionStrategy, Component, effect, inject } from '@angular/core';
import { Router } from '@angular/router';

import { AlgoStore } from '../../core/algo.store';

/** Wider than this, the list sits beside the details, so open the first algo. */
export const TWO_PANE_QUERY = '(min-width: 721px)';

@Component({
  selector: 'k-algo-index',
  template: `
    <div class="hint">
      <p class="muted">Pick an algo to see today's answer and its history.</p>
    </div>
  `,
  styles: `
    .hint { height: 100%; display: grid; place-items: center; padding: 24px; text-align: center; }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AlgoIndex {
  private readonly store = inject(AlgoStore);
  private readonly router = inject(Router);
  private readonly doc = inject(DOCUMENT);

  constructor() {
    effect(() => {
      const first = this.store.algos()[0];
      const wide = this.doc.defaultView?.matchMedia?.(TWO_PANE_QUERY).matches ?? false;
      if (first && wide) {
        void this.router.navigate(['/algos', first.id], { replaceUrl: true });
      }
    });
  }
}
