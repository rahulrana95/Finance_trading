import { ChangeDetectionStrategy, Component, DestroyRef, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { MenuItem } from 'primeng/api';
import { Menu } from 'primeng/menu';
import { Skeleton } from 'primeng/skeleton';
import { filter, map } from 'rxjs';

import { AlgoStore } from '../../core/algo.store';
import { AuthService } from '../../core/auth.service';
import { Market, Mode } from '../../core/contract';
import { ActionChip } from '../../shared/action-chip';
import { Logo } from '../../shared/logo';
import { ThemeToggle } from '../../shared/theme-toggle';
import { listNote } from '../algos/insights';

const DETAIL_URL = /^\/algos\/[^/?#]+/;

/** The signed-in frame: top bar, algo list on the left, the chosen algo on the right. */
@Component({
  selector: 'k-shell',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, Menu, Skeleton, ActionChip, Logo, ThemeToggle],
  templateUrl: './shell.html',
  styleUrl: './shell.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Shell {
  protected readonly store = inject(AlgoStore);
  protected readonly auth = inject(AuthService);
  private readonly router = inject(Router);

  private readonly url = toSignal(
    this.router.events.pipe(
      filter((e) => e instanceof NavigationEnd),
      map(() => this.router.url),
    ),
    { initialValue: this.router.url },
  );
  protected readonly detailOpen = computed(() => DETAIL_URL.test(this.url()));
  protected readonly paper = computed(() => (this.auth.me()?.mode ?? Mode.PAPER) === Mode.PAPER);
  protected readonly marketOpen = computed(() => this.store.market() === Market.OPEN);
  protected readonly email = computed(() => this.auth.me()?.email ?? '');
  protected readonly initial = computed(() => this.email().charAt(0).toUpperCase() || '?');
  protected readonly note = listNote;
  protected readonly placeholders = [1, 2, 3, 4, 5];

  protected readonly menu = computed<MenuItem[]>(() => [
    { label: this.email(), disabled: true },
    { separator: true },
    { label: 'Sign out', command: () => void this.signOut() },
  ]);

  constructor() {
    this.store.start();
    inject(DestroyRef).onDestroy(() => this.store.stop());
  }

  async signOut(): Promise<void> {
    await this.auth.signOut();
    await this.router.navigateByUrl('/');
  }
}
