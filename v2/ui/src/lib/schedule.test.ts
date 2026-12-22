import { describe, expect, it } from 'vitest'
import { nextScan } from './schedule'

const ist = (local: string) => new Date(`${local}+05:30`)

describe('nextScan', () => {
  it('is 18:30 IST today when that is still ahead on a weekday', () => {
    expect(nextScan(ist('2026-12-04T11:52:00'))).toEqual(ist('2026-12-04T18:30:00'))
  })
  it('moves to the next weekday after the evening scan, and skips the weekend', () => {
    expect(nextScan(ist('2026-12-03T18:30:00'))).toEqual(ist('2026-12-04T18:30:00'))
    expect(nextScan(ist('2026-12-04T19:00:00'))).toEqual(ist('2026-12-07T18:30:00'))
    expect(nextScan(ist('2026-12-05T11:52:00'))).toEqual(ist('2026-12-07T18:30:00'))
  })
  it('reads the India date, not the UTC one, just after midnight IST', () => {
    expect(nextScan(ist('2026-12-08T00:30:00'))).toEqual(ist('2026-12-08T18:30:00'))
  })
  it('uses the current time when none is given', () => {
    expect(nextScan().getTime()).toBeGreaterThan(Date.now())
  })
})
