import { ChangeDetectionStrategy, Component, input } from '@angular/core';

/** The mark: a dark rounded square with three rising bars, plus the word. */
@Component({
  selector: 'k-logo',
  template: `
    <svg [attr.width]="size()" [attr.height]="size()" viewBox="0 0 32 32" aria-hidden="true">
      <rect width="32" height="32" rx="8" class="box" />
      <rect x="8" y="18" width="4" height="7" class="bar b1" />
      <rect x="14" y="13" width="4" height="12" class="bar b2" />
      <rect x="20" y="7" width="4" height="18" class="bar b3" />
    </svg>
    @if (word()) {
      <span class="word">Koshava</span>
    }
  `,
  styles: `
    :host { display: inline-flex; align-items: center; gap: 10px; }
    .box { fill: var(--k-ink); }
    .bar { fill: var(--k-bg); transform-box: fill-box; transform-origin: bottom; }
    :host(.animated) .bar { animation: rise 900ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
    :host(.animated) .b2 { animation-delay: 120ms; }
    :host(.animated) .b3 { animation-delay: 240ms; }
    .word { font-weight: 650; letter-spacing: -0.02em; font-size: 17px; color: var(--k-ink); }
    @keyframes rise { from { transform: scaleY(0.15); opacity: 0; } to { transform: scaleY(1); opacity: 1; } }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Logo {
  readonly size = input(28);
  readonly word = input(true);
}
