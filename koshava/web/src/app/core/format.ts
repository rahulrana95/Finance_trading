/** Number and time formatting for Indian rupees and IST. Pure functions. */
import { C } from './contract';

const INR = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });
const NUM = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 2 });
const LAKH = 100_000;
const MINUTE_MS = 60_000;
const DATE = new Intl.DateTimeFormat('en-IN', {
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  timeZone: C.TIMEZONE,
});
const SHORT_DATE = new Intl.DateTimeFormat('en-IN', {
  day: 'numeric',
  month: 'short',
  timeZone: C.TIMEZONE,
});
const TIME = new Intl.DateTimeFormat('en-IN', {
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
  timeZone: C.TIMEZONE,
});

const sign = (n: number): string => (n > 0 ? '+' : n < 0 ? '−' : '');

/** ₹1,50,473 with a + or − sign when `signed`. */
export function rupees(n: number, signed = false): string {
  return `${signed ? sign(n) : n < 0 ? '−' : ''}₹${INR.format(Math.abs(n))}`;
}

/** ₹13.4 L for large amounts. */
export function lakhs(n: number, signed = false): string {
  const v = (Math.abs(n) / LAKH).toFixed(Math.abs(n) >= 100 * LAKH ? 1 : 2);
  return `${signed ? sign(n) : n < 0 ? '−' : ''}₹${v} L`;
}

export function points(n: number): string {
  return NUM.format(n);
}

export function percent(n: number, signed = true): string {
  return `${signed ? sign(n) : ''}${Math.abs(n).toFixed(1)}%`;
}

/** '2 Nov 2026' for an ISO date (yyyy-mm-dd) or timestamp. */
export function day(iso: string, withYear = true): string {
  const d = new Date(iso.length === 10 ? `${iso}T12:00:00Z` : iso);
  return (withYear ? DATE : SHORT_DATE).format(d);
}

/** '15:20' in IST. */
export function clock(d: Date): string {
  return TIME.format(d);
}

/** 'just now', '2 min ago', '1 h 5 min ago'. */
export function ago(from: Date, now: Date): string {
  const mins = Math.max(0, Math.floor((now.getTime() - from.getTime()) / MINUTE_MS));
  return mins === 0 ? 'just now' : `${span(mins)} ago`;
}

/** 'in 3 min', 'in 1 h 40 min'. */
export function until(to: Date, now: Date): string {
  const mins = Math.max(0, Math.ceil((to.getTime() - now.getTime()) / MINUTE_MS));
  return mins === 0 ? 'now' : `in ${span(mins)}`;
}

function span(mins: number): string {
  const h = Math.floor(mins / 60);
  const m = mins % 60;
  if (h === 0) {
    return `${m} min`;
  }
  return m === 0 ? `${h} h` : `${h} h ${m} min`;
}
