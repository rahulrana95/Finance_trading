import { ChangeDetectionStrategy, Component } from '@angular/core';
import { RouterLink } from '@angular/router';

import { C } from '../../core/contract';
import { Logo } from '../../shared/logo';
import { RisingChart } from '../../shared/rising-chart';
import { ThemeToggle } from '../../shared/theme-toggle';

/** Public front page. Uses only the shared constants: no performance numbers are shown here. */
@Component({
  selector: 'k-landing',
  imports: [RouterLink, Logo, RisingChart, ThemeToggle],
  templateUrl: './landing.html',
  styleUrl: './landing.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Landing {
  protected readonly C = C;
  protected readonly steps = [
    {
      icon: 'clock',
      title: `Checks ${C.CHECK_START}–${C.CHECK_END}`,
      body: `Every ${C.CHECK_EVERY_MINUTES} minutes before the close, each algo reads the day's Nifty bar and says enter or no entry, with the reason.`,
    },
    {
      icon: 'legs',
      title: 'Both legs, hedge first',
      body: `Strikes ${C.SPREAD_WIDTH_POINTS} points apart, written the way your broker lists them. Copy the hedge, buy it, then sell the short.`,
    },
    {
      icon: 'shield',
      title: 'Worst case in rupees',
      body: `Before you place anything you see the most you could lose at your size, and whether the credit clears ${C.MIN_CREDIT_POINTS} points.`,
    },
  ];
  protected readonly promises = [
    ['Suggestions only', 'Koshava never places an order and holds no broker keys.'],
    ['Paper first', 'New algos run on paper for 8 weeks before real money.'],
    ['Honest numbers', 'Walk-forward results are shown before backtests, with the worst trade beside them.'],
  ];
}
