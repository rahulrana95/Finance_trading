import { useMemo, useState } from 'react'
import type { Screen, Signal } from '../../api/types'
import { SIGNAL_NOTE } from '../../constants'
import { pct, price } from '../../lib/format'
import { addDays, countSince, rise } from '../../lib/signals'
import { sortRows, useSort, type SortValue } from '../../lib/sort'
import { SortTh } from '../SortTh'
import { Card, Pill, State } from '../ui'
import { MarketChart } from './MarketChart'
import { SignalChart } from './SignalChart'

type Column = 'day' | 'name' | 'below' | 'market' | 'rise3' | 'rise6' | 'rise12' | 'worst'
const missing = -999
const PAGE_ROWS = 15

export function signalValue(s: Signal, column: Column): SortValue {
  const values: Record<Column, SortValue> = {
    day: s.day, name: s.name, below: s.belowPct, market: s.marketBelowPct,
    rise3: s.best[1] ?? missing, rise6: s.best[2] ?? missing, rise12: s.best[3] ?? missing, worst: s.worst12m ?? missing,
  }
  return values[column]
}

/** Every past signal, how it turned out, and charts that show where it sat. */
export function PastSignals({ screen }: { screen: Screen }) {
  const [onlySteady, setOnlySteady] = useState(true)
  const [picked, setPicked] = useState<Signal>()
  const [showAll, setShowAll] = useState(false)
  const [sort, onSort] = useSort<Column>({ key: 'day', dir: 'desc' })
  const head = { sort, onSort }
  const shown = useMemo(() => sortRows(screen.signals.filter((s) => !onlySteady || s.steady), sort, signalValue), [screen.signals, onlySteady, sort])
  const today = screen.createdAt.slice(0, 10)
  const periods = [countSince(shown, addDays(today, -365 * 5), 'Last 5 years'), countSince(shown, addDays(today, -365 * 10), 'Last 10 years')]
  return (
    <Card title={`Past signals (${shown.length})`}>
      <p className="muted small">{SIGNAL_NOTE}</p>
      <ul className="period-counts" aria-label="Signals by period">
        {periods.map((p) => (
          <li key={p.label}><span className="strong">{p.label}:</span> {p.signals} signals in {p.falls} separate market falls; {p.rose20} of {p.known} with a full year behind them rose 20% within a year.</li>
        ))}
      </ul>
      <MarketChart series={screen.marketSeries} signals={shown} selected={picked?.day} />
      <label className="check"><input type="checkbox" checked={onlySteady} onChange={(e) => setOnlySteady(e.target.checked)} /> Only signals from steady, growing businesses</label>
      {picked && <SignalChart key={`${picked.symbol}-${picked.day}`} signal={picked} />}
      <State loading={false} error={undefined} empty={!shown.length && 'No past signal.'}>
        <div className="table-wrap">
          <table aria-label="Past signals">
            <thead>
              <tr>
                <SortTh label="Date" column="day" {...head} />
                <SortTh label="Stock" column="name" {...head} />
                <SortTh label="Stock down" column="below" numeric {...head} />
                <SortTh label="Nifty down" column="market" numeric {...head} />
                <th className="right">Buy price</th>
                <SortTh label="Best in 3 months" column="rise3" numeric {...head} />
                <SortTh label="Best in 6 months" column="rise6" numeric {...head} />
                <SortTh label="Best in a year" column="rise12" numeric {...head} />
                <SortTh label="Lowest in a year" column="worst" numeric {...head} />
                <th>Chart</th>
              </tr>
            </thead>
            <tbody>
              {(showAll ? shown : shown.slice(0, PAGE_ROWS)).map((s) => (
                <tr key={`${s.symbol}-${s.day}`} className={s === picked ? 'row-next' : undefined}>
                  <td>{s.day}</td>
                  <td><span className="strong">{s.name}</span> {s.steady && <Pill kind="good">Steady</Pill>}</td>
                  <td className="right num">{pct(s.belowPct)}</td>
                  <td className="right num">{pct(s.marketBelowPct)}</td>
                  <td className="right num">{price(s.price)}</td>
                  <td className="right num">{rise(s.best[1])}</td>
                  <td className="right num">{rise(s.best[2])}</td>
                  <td className="right num strong">{rise(s.best[3])}</td>
                  <td className="right num">{rise(s.worst12m)}</td>
                  <td><button type="button" className="link-button" onClick={() => setPicked(s)}>Show</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {shown.length > PAGE_ROWS && (
          <button type="button" className="button" onClick={() => setShowAll(!showAll)}>{showAll ? `Show the first ${PAGE_ROWS}` : `Show all ${shown.length}`}</button>
        )}
      </State>
    </Card>
  )
}
