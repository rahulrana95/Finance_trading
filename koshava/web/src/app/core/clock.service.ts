import { DestroyRef, Injectable, inject, signal } from '@angular/core';

export const TICK_MS = 30_000;

/** The current time as a signal, updated every TICK_MS. Tests replace it. */
@Injectable({ providedIn: 'root' })
export class ClockService {
  readonly now = signal(new Date());

  constructor() {
    const id = setInterval(() => this.now.set(new Date()), TICK_MS);
    inject(DestroyRef).onDestroy(() => clearInterval(id));
  }
}
