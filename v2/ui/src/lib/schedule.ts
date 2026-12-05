// When the next scheduled scan runs: 18:30 India time on weekdays (exchange holidays are not known yet).
import { SCAN_HOUR_IST, SCAN_MINUTE_IST } from '../constants'

const IST_OFFSET_MS = 330 * 60 * 1000
const DAY_MS = 24 * 60 * 60 * 1000

/** The next weekday 18:30 IST after `now`. */
export function nextScan(now: Date = new Date()): Date {
  const ist = new Date(now.getTime() + IST_OFFSET_MS) // the India wall clock, read through the UTC fields
  let at = Date.UTC(ist.getUTCFullYear(), ist.getUTCMonth(), ist.getUTCDate(), SCAN_HOUR_IST, SCAN_MINUTE_IST)
  const weekend = (t: number) => [0, 6].includes(new Date(t).getUTCDay())
  while (at <= ist.getTime() || weekend(at)) at += DAY_MS
  return new Date(at - IST_OFFSET_MS)
}
