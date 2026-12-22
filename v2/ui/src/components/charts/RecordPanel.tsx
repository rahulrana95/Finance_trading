import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../api'
import type { Bar, SnapshotSummary } from '../../api/types'
import { ROUTES } from '../../constants'
import { messageOf } from '../../lib/errors'
import { downloadText, fileName } from '../../lib/download'
import { barTime, columnsFor, formatNumber, periodSummary, record, toCsv } from '../../lib/recording'
import { Card } from '../ui'
import type { ChartReading, Period } from './PriceChart'

export const MAX_ROWS = 5000
const SHOWN_ROWS = 300

interface Props {
  symbol: string
  interval: string
  bars: Bar[]
  reading: ChartReading
  periods: Period[]
  onRemove: (index: number) => void
  onClear: () => void
}

const pct = (v: number | null) => (v === null ? '–' : `${v > 0 ? '+' : ''}${v.toFixed(2)}%`)

export function RecordPanel({ symbol, interval, bars, reading, periods, onRemove, onClear }: Props) {
  const [pick, setPick] = useState(0)
  const [name, setName] = useState('')
  const [note, setNote] = useState('')
  const [saved, setSaved] = useState<SnapshotSummary>()
  const [error, setError] = useState<string>()
  const [busy, setBusy] = useState(false)
  const columns = columnsFor(reading.settings)
  const recorded = record(bars, reading.settings, reading.results, periods)
  const total = recorded.reduce((n, p) => n + p.rows.length, 0)
  const shownAt = Math.min(pick, recorded.length - 1)
  const current = recorded[shownAt]!
  const tooBig = total > MAX_ROWS

  const save = async () => {
    setError(undefined)
    if (!name.trim()) return setError('Give the recording a name.')
    setBusy(true)
    try {
      setSaved(await api.saveSnapshot({ name: name.trim(), symbol, interval, note: note.trim(), body: { indicators: reading.settings, columns, periods: recorded } }))
      setName('')
      setNote('')
    } catch (e) {
      setError(messageOf(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <Card title={`Recorded periods (${periods.length})`} aside={periods.length > 0 && <button type="button" className="link-button" onClick={onClear}>Clear all</button>}>
      {periods.length === 0 ? (
        <p className="muted">No periods yet. Turn on Record and drag across the chart, or add what is on screen.</p>
      ) : (
        <>
          <p className="small muted">
            Settings: {reading.settings.map((s) => `${s.name}(${s.params.join(', ')})`).join(' · ') || 'no indicators'} · {total} bars
          </p>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>#</th><th>From</th><th>To</th><th className="right">Bars</th><th className="right">Move</th><th className="right">Worst dip</th><th /></tr>
              </thead>
              <tbody>
                {recorded.map((p, n) => {
                  const s = periodSummary(p)
                  return (
                    <tr key={`${p.start}-${p.end}`} className={n === pick ? 'row-next' : undefined}>
                      <td><button type="button" className="link-button" onClick={() => setPick(n)}>Period {n + 1}</button></td>
                      <td>{barTime(p.start, interval)}</td>
                      <td>{barTime(p.end, interval)}</td>
                      <td className="right">{s.bars}</td>
                      <td className="right">{pct(s.movePct)}</td>
                      <td className="right">{pct(s.worstPct)}</td>
                      <td className="right"><button type="button" className="link-button" aria-label={`Remove period ${n + 1}`} onClick={() => { onRemove(n); setPick(0) }}>Remove</button></td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          <>
              <h3 className="small">Period {shownAt + 1}: every value</h3>
              <div className="table-wrap values">
                <table aria-label="Recorded values">
                  <thead>
                    <tr>{columns.map((c) => <th key={c} className={c === 'time' ? undefined : 'right'}>{c}</th>)}</tr>
                  </thead>
                  <tbody>
                    {current.rows.slice(0, SHOWN_ROWS).map((row) => (
                      <tr key={row[0]}>
                        {row.map((v, i) => <td key={columns[i]} className={i ? 'right' : undefined}>{i ? formatNumber(v, 4) : barTime(Number(v), interval)}</td>)}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {current.rows.length > SHOWN_ROWS && <p className="small muted">Showing the first {SHOWN_ROWS} of {current.rows.length} bars. The download and the saved copy have them all.</p>}
          </>
          <div className="save-row">
            <button type="button" className="button" onClick={() => downloadText(fileName(symbol, interval, 'periods'), toCsv(columns, recorded))}>Download CSV</button>
            <label>
              <span className="small muted">Name</span>
              <input aria-label="Recording name" value={name} maxLength={80} onChange={(e) => setName(e.target.value)} placeholder="MACD crossing 0" />
            </label>
            <label className="grow">
              <span className="small muted">Note</span>
              <input aria-label="Recording note" value={note} maxLength={1000} onChange={(e) => setNote(e.target.value)} placeholder="What are you looking for?" />
            </label>
            <button type="button" className="button primary" disabled={busy || tooBig} onClick={save}>{busy ? 'Saving…' : 'Save recording'}</button>
          </div>
          {tooBig && <p className="error" role="alert">That is {total} bars; one recording holds at most {MAX_ROWS}. Remove a period or pick shorter ones.</p>}
        </>
      )}
      {error && <p className="error" role="alert">{error}</p>}
      {saved && (
        <p role="status" className="small">
          Saved “{saved.name}”. <Link to={`${ROUTES.recordings}?id=${saved.id}`}>Analyse it</Link>
        </p>
      )}
    </Card>
  )
}
