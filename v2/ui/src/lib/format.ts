import { BANNER_LIVE, BANNER_MOCK } from '../constants'

const inr2 = new Intl.NumberFormat('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })

/** A price with paise: 1607.9 -> "₹1,607.90". */
export const price = (value: number): string => `₹${inr2.format(value)}`
export const pct = (value: number, digits = 1): string => `${value.toFixed(digits)}%`
/** The banner under the menu, by where the data comes from. */
export const bannerText = (live: boolean): string => (live ? BANNER_LIVE : BANNER_MOCK)
const IST_PARTS = new Intl.DateTimeFormat('en-IN', {
  day: 'numeric', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit', hour12: true, timeZone: 'Asia/Kolkata',
})
/** A moment in India time with the year and am/pm: "5 Dec 2026, 11:52 am IST". */
export function dateTime(iso: string): string {
  const part = Object.fromEntries(IST_PARTS.formatToParts(new Date(iso)).map((p) => [p.type, p.value]))
  return `${part.day} ${part.month} ${part.year}, ${part.hour}:${part.minute} ${String(part.dayPeriod).toLowerCase()} IST`
}
export const day = (iso: string): string =>
  new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'Asia/Kolkata' })

const inr0 = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 })
/** Whole rupees with Indian grouping: 83333.3 -> "₹83,333". */
export const rupees = (value: number): string => `₹${inr0.format(value)}`
/** A plain number with Indian grouping: 22427.4 -> "22,427". */
export const whole = (value: number): string => inr0.format(value)
/** Months as "4.1 mo", or years once it is a year or more: "1.2 yrs". A dash when unknown. */
export const months = (value: number | null): string =>
  value === null ? '–' : value >= 12 ? `${(value / 12).toFixed(1)} yrs` : `${value.toFixed(1)} mo`
/** A change with its sign: "+13%", "−31%". */
export const signed = (value: number, digits = 0): string => `${value >= 0 ? '+' : '−'}${Math.abs(value).toFixed(digits)}%`
/** "Mar 2020". */
export const monthYear = (iso: string): string => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-IN', { month: 'short', year: 'numeric', timeZone: 'UTC' })
/** How long ago, in plain words: "5 hours ago". */
export function ago(iso: string, now: Date = new Date()): string {
  const minutes = Math.max(0, Math.round((now.getTime() - new Date(iso).getTime()) / 60000))
  if (minutes < 60) return minutes <= 1 ? 'just now' : `${minutes} minutes ago`
  const hours = Math.round(minutes / 60)
  if (hours < 48) return hours === 1 ? '1 hour ago' : `${hours} hours ago`
  return `${Math.round(hours / 24)} days ago`
}

const CRORE = 1e7
const LAKH = 1e5
const inr1 = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 1 })
/** Rupees in crores, or lakh crores for the largest: "₹7,543 Cr", "₹19.3 L Cr", "₹45 L". */
export function crores(value: number | null): string {
  if (value === null) return '–'
  if (value >= LAKH * CRORE) return `₹${inr1.format(value / (LAKH * CRORE))} L Cr`
  if (value >= CRORE) return `₹${inr0.format(value / CRORE)} Cr`
  return `₹${inr0.format(value / LAKH)} L`
}
/** A count of shares in lakhs or crores: "12.3 L", "1.2 Cr". */
export const shares = (value: number): string => (value >= CRORE ? `${inr1.format(value / CRORE)} Cr` : `${inr1.format(value / LAKH)} L`)
/** "30 Sep 2026" from an ISO date. */
export const shortDay = (iso: string): string => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
