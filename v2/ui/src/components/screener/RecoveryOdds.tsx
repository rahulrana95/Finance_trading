import { useState } from 'react'
import type { MarketState, Screen } from '../../api/types'
import { HORIZONS, LEVELS, MARKET_ROW_LABEL, ODDS_NOTE, TARGETS } from '../../constants'
import { cellOf, oddsFor } from '../../lib/screen'
import { Card } from '../ui'

const MONTHS_LABEL: Record<number, string> = { 1: 'Within 1 month', 3: 'Within 3 months', 6: 'Within 6 months', 12: 'Within a year' }

/** If a stock has fallen this far, how often did it rise by each target, and how fast? */
export function RecoveryOdds({ screen }: { screen: Screen }) {
  const [level, setLevel] = useState(25)
  const [market, setMarket] = useState<MarketState>(screen.market)
  const [steady, setSteady] = useState(true)
  const odds = oddsFor(screen, level, steady, market)
  return (
    <Card title="Chance of a rise after a fall">
      <div className="filters">
        <label>Stock is down at least
          <select value={level} onChange={(e) => setLevel(Number(e.target.value))}>
            {LEVELS.map((l) => <option key={l} value={l}>{l}% from its 1-year high</option>)}
          </select>
        </label>
        <label>Whole market (Nifty)
          <select value={market} onChange={(e) => setMarket(e.target.value as MarketState)}>
            {(['deep', 'down', 'fine'] as const).map((m) => <option key={m} value={m}>{MARKET_ROW_LABEL[m]}{m === screen.market ? ' (today)' : ''}</option>)}
          </select>
        </label>
        <label>Stocks
          <select value={steady ? 'steady' : 'all'} onChange={(e) => setSteady(e.target.value === 'steady')}>
            <option value="steady">Steady, growing businesses</option><option value="all">All stocks</option>
          </select>
        </label>
      </div>
      <p className="muted small">{odds ? `${odds.events} past falls like this since 2016. ` : ''}{ODDS_NOTE}</p>
      <div className="table-wrap">
        <table aria-label="Chance of a rise">
          <thead>
            <tr><th>Rise from the buy price</th>{HORIZONS.map((m) => <th key={m} className="right">{MONTHS_LABEL[m]}</th>)}</tr>
          </thead>
          <tbody>
            {TARGETS.map((t) => (
              <tr key={t}>
                <td className="strong">+{t}%</td>
                {HORIZONS.map((m) => {
                  const c = cellOf(odds, t, m)
                  return (
                    <td key={m} className="right num">
                      {c && c.total ? <><span className="strong">{c.pct.toFixed(0)}%</span> <span className="muted small">({c.low.toFixed(0)}–{c.high.toFixed(0)})</span></> : '–'}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {odds && odds.eventsWithYear > 0 && <p className="muted small">After a year {odds.higherAfter12mPct.toFixed(0)}% were higher than the buy price; {odds.fellFurtherPct.toFixed(0)}% first fell another 20%.</p>}
    </Card>
  )
}
