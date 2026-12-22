import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { YearResult } from '../core/api.types';
import { percent } from '../core/format';

export const CHART = { width: 640, height: 200, top: 18, bottom: 26, left: 44, right: 8, gap: 0.32 };

interface Bar {
  year: number;
  x: number;
  y: number;
  w: number;
  h: number;
  loss: boolean;
  label: string;
  labelY: number;
}

/** Return by year. A 0 line, a labelled axis, losing years in orange. */
@Component({
  selector: 'k-year-chart',
  template: `
    <div class="scroll">
      <svg [attr.viewBox]="'0 0 ' + C.width + ' ' + C.height" role="img" [attr.aria-label]="summary()">
        <text class="axis" [attr.x]="C.left - 8" [attr.y]="scale().topY + 4" text-anchor="end">{{ scale().topLabel }}</text>
        <text class="axis" [attr.x]="C.left - 8" [attr.y]="scale().zeroY + 4" text-anchor="end">0%</text>
        @if (scale().bottomLabel) {
          <text class="axis" [attr.x]="C.left - 8" [attr.y]="scale().bottomY + 4" text-anchor="end">{{ scale().bottomLabel }}</text>
        }
        <line class="zero" [attr.x1]="C.left" [attr.x2]="C.width - C.right" [attr.y1]="scale().zeroY" [attr.y2]="scale().zeroY" />
        @for (b of bars(); track b.year) {
          <g [class.loss]="b.loss">
            <rect class="bar" [attr.x]="b.x" [attr.y]="b.y" [attr.width]="b.w" [attr.height]="b.h" rx="3" />
            <text class="val" [attr.x]="b.x + b.w / 2" [attr.y]="b.labelY" text-anchor="middle">{{ b.label }}</text>
            <text class="axis" [attr.x]="b.x + b.w / 2" [attr.y]="C.height - 6" text-anchor="middle">{{ b.year }}</text>
          </g>
        }
      </svg>
    </div>
  `,
  styles: `
    :host { display: block; }
    .scroll { overflow-x: auto; }
    svg { display: block; width: 100%; max-width: 760px; min-width: 420px; height: auto; font-family: var(--k-font); }
    .axis { fill: var(--k-muted); font-size: 11px; font-variant-numeric: tabular-nums; }
    .val { fill: var(--k-ink2); font-size: 11px; font-weight: 600; font-variant-numeric: tabular-nums; }
    .zero { stroke: var(--k-ink2); stroke-width: 1; }
    .bar { fill: var(--k-bar); transform-box: fill-box; transform-origin: bottom; animation: grow 600ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
    .loss .bar { fill: var(--k-neg); transform-origin: top; }
    .loss .val { fill: var(--k-neg); }
    @keyframes grow { from { transform: scaleY(0); } to { transform: scaleY(1); } }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class YearChart {
  readonly years = input.required<YearResult[]>();
  protected readonly C = CHART;

  protected readonly scale = computed(() => {
    const values = this.years().map((y) => y.roiPct);
    const max = Math.max(0, ...values);
    const min = Math.min(0, ...values);
    const span = max - min || 1;
    const plot = CHART.height - CHART.top - CHART.bottom;
    const y = (v: number) => CHART.top + ((max - v) / span) * plot;
    return {
      y,
      zeroY: y(0),
      topY: y(max),
      bottomY: y(min),
      topLabel: percent(max),
      bottomLabel: min < 0 ? percent(min) : '',
    };
  });

  protected readonly bars = computed<Bar[]>(() => {
    const years = this.years();
    const { y, zeroY } = this.scale();
    const slot = (CHART.width - CHART.left - CHART.right) / Math.max(years.length, 1);
    const w = slot * (1 - CHART.gap);
    return years.map((r, i) => {
      const loss = r.roiPct < 0;
      const top = loss ? zeroY : y(r.roiPct);
      const h = Math.max(1, Math.abs(y(r.roiPct) - zeroY));
      return {
        year: r.year,
        x: CHART.left + i * slot + (slot - w) / 2,
        y: top,
        w,
        h,
        loss,
        label: percent(r.roiPct),
        labelY: loss ? top + h + 13 : top - 5,
      };
    });
  });

  protected readonly summary = computed(
    () => `Return by year: ${this.years().map((y) => `${y.year} ${percent(y.roiPct)}`).join(', ')}`,
  );
}
