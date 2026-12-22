import type { ScreenRow } from '../../api/types'
import { CAUSE_TITLE, NSE_QUOTE_URL, SCREENER_URL, WHY_NOTE } from '../../constants'
import { price, shortDay, signed } from '../../lib/format'

const maybe = (value: number | null): string => (value === null ? 'not known' : signed(value))

/** Why the stock fell, set against the market, its industry, its results and its biggest drops. */
export function WhyBox({ row }: { row: ScreenRow }) {
  const w = row.why
  const own = -row.belowPct
  const sectorLine =
    w.sectorPct === null
      ? 'No other stock from its industry in the list to compare with.'
      : `${row.industry} stocks (${w.sectorPeers}) over the same days: median ${signed(w.sectorPct)}, so ${
          w.sectorPct <= own * 0.6 ? 'most of the fall was industry-wide' : 'it fell much more than its industry'
        }.`
  return (
    <div className="why" aria-label={`Why ${row.name} fell`}>
      <h4>Why it fell: {CAUSE_TITLE[w.cause]}</h4>
      <ul>
        <li>
          Fell {row.belowPct.toFixed(0)}% from {price(w.peakPrice)} on {shortDay(w.peakDay)} to {price(row.lastPrice)}.
        </li>
        <li>Nifty over the same days: {maybe(w.niftyPct)}.</li>
        <li>{sectorLine}</li>
        <li>
          {w.quarter
            ? `Latest quarter (to ${shortDay(w.quarter)}) against the same quarter a year earlier: revenue ${maybe(w.revenueYoyPct)}, profit ${maybe(w.profitYoyPct)}.`
            : 'No quarterly results available.'}
        </li>
        {w.drops.length > 0 && (
          <li>
            Biggest one-day drops since the high:{' '}
            {w.drops.map((d) => `${signed(d.pct, 1)} on ${shortDay(d.day)}${d.volumeTimes === null ? '' : ` (${d.volumeTimes.toFixed(1)}× normal volume)`}`).join('; ')}.
          </li>
        )}
      </ul>
      <p className="muted small">
        {WHY_NOTE}{' '}
        <a href={`${NSE_QUOTE_URL}${encodeURIComponent(row.symbol)}`} target="_blank" rel="noreferrer">NSE announcements</a> ·{' '}
        <a href={`${SCREENER_URL}${encodeURIComponent(row.symbol)}/`} target="_blank" rel="noreferrer">Results on Screener</a>
      </p>
    </div>
  )
}
