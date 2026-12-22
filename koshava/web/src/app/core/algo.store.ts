import { Injectable, computed, inject, signal } from '@angular/core';

import { ApiService } from './api.service';
import { AlgoCard, AlgoList } from './api.types';
import { C } from './contract';

export const LOAD_ERROR = 'Could not reach the server. Showing the last answer we had.';
export const REFRESH_MS = C.CHECK_EVERY_MINUTES * 60_000;

/** The algo list with today's answers, refreshed every CHECK_EVERY_MINUTES while the app is open. */
@Injectable({ providedIn: 'root' })
export class AlgoStore {
  private readonly api = inject(ApiService);
  private timer?: ReturnType<typeof setInterval>;

  readonly data = signal<AlgoList | null>(null);
  readonly error = signal<string | null>(null);
  readonly loading = signal(false);
  readonly algos = computed(() => this.data()?.algos ?? []);
  readonly market = computed(() => this.data()?.market ?? null);

  load(): void {
    this.loading.set(true);
    this.api.algos().subscribe({
      next: (d) => {
        this.data.set(d);
        this.error.set(null);
        this.loading.set(false);
      },
      error: () => {
        this.error.set(LOAD_ERROR);
        this.loading.set(false);
      },
    });
  }

  start(): void {
    if (this.timer === undefined) {
      this.load();
      this.timer = setInterval(() => this.load(), REFRESH_MS);
    }
  }

  stop(): void {
    clearInterval(this.timer);
    this.timer = undefined;
  }

  byId(id: string): AlgoCard | undefined {
    return this.algos().find((a) => a.id === id);
  }
}
