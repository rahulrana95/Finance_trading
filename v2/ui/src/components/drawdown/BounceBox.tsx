import type { Odds, ScreenRow } from '../../api/types'
import { BOUNCE_HIGH_PCT, BOUNCE_MEDIUM_PCT, BOUNCE_MONTHS, BOUNCE_TARGET_PCT, LEVELS_NOTE, TURN_NOTE } from '../../constants'
import { price, shortDay, signed, shares } from '../../lib/format'
import type { Levels, Turn, Zone } from '../../lib/levels'
import { cellOf } from '../../lib/screen'

const LABEL = { high: 'High', medium: 'Medium', low: 'Low' } as const
export const bounceLevel = (pct: number | undefined): keyof typeof LABEL =>
  pct === undefined ? 'low' : pct >= BOUNCE_HIGH_PCT ? 'high' : pct >= BOUNCE_MEDIUM_PCT ? 'medium' : 'low'

function ZoneList({ title, items, empty }: { title: string; items: Zone[]; empty: string }) {
  return (
    <div>
      <h5>{title}</h5>
      {items.length === 0 ? (
        <p className="muted small">{empty}</p>
      ) : (
        <ul className="zones">
          {items.map((z) => (
            <li key={z.price}>
              <b>{price(z.price)}</b> <span className="dist">{signed(z.distancePct, 1)}</span>
              <span className="muted small"> · turned here {z.touches === 1 ? 'once' : `${z.touches} times`}, last {shortDay(z.lastDay)}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

/** How likely a bounce is (measured odds), where the floors and ceilings are, and whether it is turning. */
export function BounceBox({ row, odds, levels, turn }: { row: ScreenRow; odds: Odds | undefined; levels: Levels | null; turn: Turn | null }) {
  const near = cellOf(odds, BOUNCE_TARGET_PCT, BOUNCE_MONTHS)?.pct
  const year = cellOf(odds, 20, 12)?.pct
  const level = bounceLevel(near)
  const roomPct = (row.yearHigh / row.lastPrice - 1) * 100
  return (
    <section className="bounce" aria-label={`Bounce check for ${row.name}`}>
      <div className="bounce-head">
        <h4>Bounce check</h4>
        <span className={`conf conf-${level}`}>{LABEL[level]} confidence</span>
      </div>
      <p>
        {near === undefined
          ? 'No similar past falls to measure a bounce from.'
          : `${Math.round(near)} of 100 similar falls rose ${BOUNCE_TARGET_PCT}% within ${BOUNCE_MONTHS} months${year === undefined ? '' : `, and ${Math.round(year)} of 100 rose 20% within a year`}.`}{' '}
        Back to its 1-year high of {price(row.yearHigh)} is <b>+{roomPct.toFixed(0)}%</b> away.
        <span className="muted small block">High: {BOUNCE_HIGH_PCT}+ of 100 rose {BOUNCE_TARGET_PCT}% within {BOUNCE_MONTHS} months; medium: {BOUNCE_MEDIUM_PCT}-{BOUNCE_HIGH_PCT - 1}; low: below {BOUNCE_MEDIUM_PCT}.</span>
      </p>
      {levels && (
        <div className="bounce-cols">
          <ZoneList title="Support below (floors)" items={levels.supports} empty="Below every turning point of the last 2 years." />
          <ZoneList title="Resistance above (ceilings)" items={levels.resistances} empty="No turning point above in the last 2 years." />
          <div>
            <h5>Range, last 2 years</h5>
            <ul className="zones">
              <li>Low <b>{price(levels.low.close)}</b> <span className="muted small">on {shortDay(levels.low.day)}</span></li>
              <li>High <b>{price(levels.high.close)}</b> <span className="muted small">on {shortDay(levels.high.day)}</span></li>
              {levels.busiest && (
                <li>Most traded between <b>{price(levels.busiest.from)}–{price(levels.busiest.to)}</b> <span className="muted small">({levels.busiest.sharePct.toFixed(0)}% of all shares)</span></li>
              )}
            </ul>
          </div>
        </div>
      )}
      <p className="muted small">{LEVELS_NOTE}</p>
      {turn && (
        <>
          <h5>Is it turning?</h5>
          <ul className="turn">
            <li>{turn.daysSinceLow === 0 ? 'At its 1-year low today' : `${turn.abovePct.toFixed(1)}% above its 1-year low of ${price(turn.low.close)} (${shortDay(turn.low.day)}, ${turn.daysSinceLow} trading days ago)`}</li>
            <li>{turn.aboveShortAvg ? 'Above' : 'Below'} its 20-day average</li>
            <li>
              {turn.volumeTimes === null
                ? 'Volume not known'
                : `Last 5 days traded ${turn.volumeTimes.toFixed(1)}× its normal volume (${shares(row.volume)} shares a day over the last month)`}
            </li>
          </ul>
          <p className="muted small">{TURN_NOTE}</p>
        </>
      )}
    </section>
  )
}
