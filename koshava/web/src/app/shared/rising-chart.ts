import { ChangeDetectionStrategy, Component } from '@angular/core';

/** Decorative chart for the landing and sign-in pages. Reveals with a transform (GPU, 60fps). */
@Component({
  selector: 'k-rising-chart',
  template: `
    <svg viewBox="0 0 400 180" aria-hidden="true">
      <defs>
        <linearGradient id="k-fill" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0" stop-color="var(--k-bar)" stop-opacity="0.22" />
          <stop offset="1" stop-color="var(--k-bar)" stop-opacity="0" />
        </linearGradient>
        <clipPath id="k-reveal"><rect class="reveal" x="0" y="0" width="400" height="180" /></clipPath>
      </defs>
      <line class="grid" x1="0" x2="400" y1="150" y2="150" />
      <line class="grid dashed" x1="0" x2="400" y1="104" y2="104" />
      <g clip-path="url(#k-reveal)">
        <path class="area" d="M0 140 L40 132 L80 136 L120 118 L160 122 L200 98 L240 104 L280 80 L320 86 L360 58 L400 46 L400 180 L0 180 Z" />
        <path class="line" d="M0 140 L40 132 L80 136 L120 118 L160 122 L200 98 L240 104 L280 80 L320 86 L360 58 L400 46" />
      </g>
      <g class="dot"><circle cx="360" cy="58" r="5" /><circle class="pulse" cx="360" cy="58" r="5" /></g>
    </svg>
  `,
  styles: `
    :host { display: block; }
    svg { width: 100%; height: auto; display: block; overflow: visible; }
    .grid { stroke: var(--k-line); stroke-width: 1; }
    .dashed { stroke-dasharray: 4 5; }
    .area { fill: url(#k-fill); }
    .line { fill: none; stroke: var(--k-bar); stroke-width: 2.5; stroke-linejoin: round; stroke-linecap: round; }
    .reveal { transform-box: fill-box; transform-origin: left; animation: reveal 1400ms cubic-bezier(0.3, 0.7, 0.2, 1) both; }
    .dot circle { fill: var(--k-bar); }
    .dot { opacity: 0; animation: fade 300ms 1300ms ease-out both; }
    .pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2200ms 1600ms ease-out infinite; }
    @keyframes reveal { from { transform: scaleX(0); } to { transform: scaleX(1); } }
    @keyframes fade { to { opacity: 1; } }
    @keyframes pulse { from { transform: scale(1); opacity: 0.5; } to { transform: scale(3.2); opacity: 0; } }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class RisingChart {}
