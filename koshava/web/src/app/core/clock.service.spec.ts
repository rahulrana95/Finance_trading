import { TestBed } from '@angular/core/testing';

import { ClockService, TICK_MS } from './clock.service';

describe('ClockService', () => {
  afterEach(() => vi.useRealTimers());

  it('ticks and stops when destroyed', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-12-22T09:50:00Z'));
    TestBed.configureTestingModule({});
    const clock = TestBed.inject(ClockService);
    expect(clock.now().toISOString()).toBe('2026-12-22T09:50:00.000Z');
    vi.advanceTimersByTime(TICK_MS);
    expect(clock.now().toISOString()).toBe('2026-12-22T09:50:30.000Z');
    TestBed.resetTestingModule();
    vi.advanceTimersByTime(TICK_MS);
    expect(clock.now().toISOString()).toBe('2026-12-22T09:50:30.000Z');
  });
});
