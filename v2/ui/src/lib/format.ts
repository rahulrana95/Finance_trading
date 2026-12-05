import { BANNER_LIVE, BANNER_MOCK } from '../constants'

const inr2 = new Intl.NumberFormat('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })

/** A price with paise: 1607.9 -> "₹1,607.90". */
export const price = (value: number): string => `₹${inr2.format(value)}`
export const pct = (value: number, digits = 1): string => `${value.toFixed(digits)}%`
/** The banner under the menu, by where the data comes from. */
export const bannerText = (live: boolean): string => (live ? BANNER_LIVE : BANNER_MOCK)
export const dateTime = (iso: string): string =>
  new Date(iso).toLocaleString('en-IN', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Asia/Kolkata' })
export const day = (iso: string): string =>
  new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'Asia/Kolkata' })
