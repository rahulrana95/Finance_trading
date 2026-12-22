import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import type { Snapshot } from '../api/types'
import { Card, State } from '../components/ui'
import { ROUTES } from '../constants'
import { messageOf } from '../lib/errors'
import { downloadText, fileName } from '../lib/download'
import { shortDay } from '../lib/format'
import { barTime, columnValues, compare, formatNumber, periodSummary, stats, toCsv, type ColumnStats } from '../lib/recording'
import { useAsync } from '../lib/useAsync'

const pct = (v: number | null) => (v === null ? '–' : `${v > 0 ? '+' : ''}${v.toFixed(2)}%`)
const share = (v: number | null | undefined) => (typeof v === 'number' ? `${Math.round(v * 100)}%` : '–')
/** The MACD line first, since crossing 0 is the usual question; otherwise the close. */
export const defaultColumn = (columns: string[]): number => {
  const macd = columns.findIndex((c) => c.startsWith('MACD') && c.endsWith('.dif'))
  return macd >= 0 ? macd : columns.indexOf('close')
}

function StatCells({ s }: { s: Partial<Record<keyof ColumnStats, number | null>> }) {
  return (
    <>
      <td className="right">{formatNumber(s.first, 4)}</td>
      <td className="right">{formatNumber(s.last, 4)}</td>
      <td className="right">{formatNumber(s.change, 4)}</td>
      <td className="right">{formatNumber(s.min, 4)}</td>
      <td className="right">{formatNumber(s.max, 4)}</td>
      <td className="right">{formatNumber(s.mean, 4)}</td>
      <td className="right">{formatNumber(s.crossUp, 1)}</td>
      <td className="right">{formatNumber(s.crossDown, 1)}</td>
      <td className="right">{share(s.rising)}</td>
    </>
  )
}
const STAT_HEAD = ['First', 'Last', 'Change', 'Low', 'High', 'Average', 'Crossed 0 up', 'Crossed 0 down', 'Rising']

function Analysis({ snap, onDeleted }: { snap: Snapshot; onDeleted: () => void }) {
  const { columns, periods, indicators } = snap.body
  const [col, setCol] = useState(() => defaultColumn(columns))
  const [pick, setPick] = useState(0)
  const [confirm, setConfirm] = useState(false)
  const [error, setError] = useState<string>()
  const cmp = compare(periods, col)
  const one = periods[pick]
  const remove = async () => {
    try {
      await api.deleteSnapshot(snap.id)
      onDeleted()
    } catch (e) {
      setError(messageOf(e))
    }
  }
  return (
    <>
      <Card
        title={snap.name}
        aside={
          <div className="save-row">
            <button type="button" className="button" onClick={() => downloadText(fileName(snap.name), toCsv(columns, periods))}>Download CSV</button>
            {confirm ? (
              <button type="button" className="button danger" onClick={remove}>Yes, delete it</button>
            ) : (
              <button type="button" className="button" onClick={() => setConfirm(true)}>Delete</button>
            )}
          </div>
        }
      >
        <p className="small muted">
          {snap.symbol} · {snap.interval} · saved {shortDay(snap.createdAt.slice(0, 10))} · {snap.periods} periods · {snap.bars} bars
        </p>
        {snap.note && <p>{snap.note}</p>}
        <p className="small">
          Settings: {indicators.map((s) => `${s.name}(${s.params.join(', ')})`).join(' · ') || 'prices only'}
        </p>
        {error && <p className="error" role="alert">{error}</p>}
      </Card>
      <Card title="Periods">
        <div className="table-wrap">
          <table>
            <thead><tr><th>#</th><th>From</th><th>To</th><th className="right">Bars</th><th className="right">Move</th><th className="right">Worst dip</th></tr></thead>
            <tbody>
              {periods.map((p, n) => {
                const s = periodSummary(p)
                return (
                  <tr key={`${p.start}-${p.end}`}>
                    <td>{n + 1}</td><td>{barTime(p.start, snap.interval)}</td><td>{barTime(p.end, snap.interval)}</td>
                    <td className="right">{s.bars}</td><td className="right">{pct(s.movePct)}</td><td className="right">{pct(s.worstPct)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </Card>
      <Card title="Compare one value across periods">
        <label className="filters">
          <span>Value</span>
          <select aria-label="Value to compare" value={col} onChange={(e) => setCol(Number(e.target.value))}>
            {columns.map((c, i) => (i ? <option key={c} value={i}>{c}</option> : null))}
          </select>
        </label>
        <div className="table-wrap">
          <table aria-label="Compare periods">
            <thead><tr><th>Period</th>{STAT_HEAD.map((h) => <th key={h} className="right">{h}</th>)}</tr></thead>
            <tbody>
              {cmp.rows.map((s, n) => <tr key={n}><td>{n + 1}</td><StatCells s={s} /></tr>)}
              <tr className="row-next"><td className="strong">Average</td><StatCells s={cmp.average} /></tr>
            </tbody>
          </table>
        </div>
        <p className="small muted">“Crossed 0” counts bars where the value went from below 0 to 0 or above (up), or the other way (down). It means most for values centred on 0, like MACD. “Rising” is the share of bars where it went up.</p>
        {columns.some((c) => c.startsWith('MACD')) && <p className="small muted">MACD columns: dif is the MACD line, dea the signal line, macd the histogram (the gap between them).</p>}
      </Card>
      <Card title="Every value in one period">
        <div className="tabs" role="group" aria-label="Period">
          {periods.map((_, n) => (
            <button key={n} type="button" className={n === pick ? 'tab on' : 'tab'} aria-pressed={n === pick} onClick={() => setPick(n)}>{n + 1}</button>
          ))}
        </div>
        {one && (
          <div className="table-wrap">
            <table aria-label="Period values">
              <thead><tr><th>Value</th>{STAT_HEAD.map((h) => <th key={h} className="right">{h}</th>)}</tr></thead>
              <tbody>
                {columns.map((c, i) => (i ? <tr key={c}><td>{c}</td><StatCells s={stats(columnValues(one, i))} /></tr> : null))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </>
  )
}

export function Recordings() {
  const [params, setParams] = useSearchParams()
  const id = Number(params.get('id')) || undefined
  const list = useAsync(() => api.listSnapshots(), [])
  const chosen = id ?? list.data?.[0]?.id
  const snap = useAsync(() => (chosen ? api.getSnapshot(chosen) : Promise.resolve(undefined)), [chosen])
  const deleted = () => {
    setParams({})
    list.reload()
  }
  return (
    <>
      <div className="page-head">
        <div>
          <h1>Recordings</h1>
          <p className="muted">Periods you recorded on the chart, with every indicator value and its settings. Compare them to see what tends to happen, for example when MACD crosses 0.</p>
        </div>
        <Link to={ROUTES.charts} className="button">Open the chart</Link>
      </div>
      <State loading={list.loading} error={list.error} empty={list.data?.length === 0 && 'Nothing recorded yet. Open the chart, turn on Record and drag across a few periods.'}>
        <div className="recordings">
          <nav aria-label="Saved recordings" className="run-list">
            {list.data?.map((s) => (
              <button key={s.id} type="button" className={s.id === chosen ? 'run-item on' : 'run-item'} onClick={() => setParams({ id: String(s.id) })}>
                <span className="strong">{s.name}</span>
                <span className="small muted">{s.symbol} · {s.interval} · {s.periods} periods</span>
              </button>
            ))}
          </nav>
          <div className="recording-body">
            <State loading={snap.loading} error={snap.error} empty={false}>
              {snap.data && <Analysis key={snap.data.id} snap={snap.data} onDeleted={deleted} />}
            </State>
          </div>
        </div>
      </State>
    </>
  )
}
