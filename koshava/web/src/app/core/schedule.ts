import { C } from './contract';

const MINUTE_MS = 60_000;
const DAY_MIN = 24 * 60;
const SATURDAY = 6;
const SUNDAY = 0;

const minutes = (hhmm: string): number => {
  const [h, m] = hhmm.split(':').map(Number);
  return h * 60 + m;
};

export const CHECK_START_MIN = minutes(C.CHECK_START);
export const CHECK_END_MIN = minutes(C.CHECK_END);

/** Minutes since midnight IST, and the IST weekday, for a moment in time. */
export function ist(now: Date): { minute: number; weekday: number; dayStartMs: number } {
  const shifted = now.getTime() + C.IST_OFFSET_MINUTES * MINUTE_MS;
  const d = new Date(shifted);
  const minute = d.getUTCHours() * 60 + d.getUTCMinutes();
  return {
    minute,
    weekday: d.getUTCDay(),
    dayStartMs: now.getTime() - (minute * MINUTE_MS + d.getUTCSeconds() * 1000 + d.getUTCMilliseconds()),
  };
}

const weekend = (weekday: number): boolean => weekday === SATURDAY || weekday === SUNDAY;

/** The next 5-minute check between CHECK_START and CHECK_END on a weekday (holidays unknown). */
export function nextCheck(now: Date): Date {
  const { minute, weekday, dayStartMs } = ist(now);
  const step = C.CHECK_EVERY_MINUTES;
  const next = minute < CHECK_START_MIN ? CHECK_START_MIN : Math.ceil(minute / step) * step;
  if (!weekend(weekday) && next <= CHECK_END_MIN) {
    return new Date(dayStartMs + next * MINUTE_MS);
  }
  let offset = 1;
  while (weekend((weekday + offset) % 7)) {
    offset += 1;
  }
  return new Date(dayStartMs + (offset * DAY_MIN + CHECK_START_MIN) * MINUTE_MS);
}

/** True between CHECK_START and CHECK_END on a weekday: the entry window. */
export function inWindow(now: Date): boolean {
  const { minute, weekday } = ist(now);
  return !weekend(weekday) && minute >= CHECK_START_MIN && minute <= CHECK_END_MIN;
}

/** When the entry window closes today (IST). */
export function windowEnd(now: Date): Date {
  return new Date(ist(now).dayStartMs + CHECK_END_MIN * MINUTE_MS);
}
