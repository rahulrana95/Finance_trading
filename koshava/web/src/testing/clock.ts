import { signal } from '@angular/core';

import { ClockService } from '../app/core/clock.service';
import { NOW } from './fixtures';

/** A ClockService whose time the test sets. */
export function fixedClock(at: Date = NOW): { provide: typeof ClockService; useValue: Pick<ClockService, 'now'> } {
  return { provide: ClockService, useValue: { now: signal(at) } };
}
