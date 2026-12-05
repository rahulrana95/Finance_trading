import { useCallback, useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api } from '../api'
import type { Bar, Candles } from '../api/types'
import { IndicatorPicker } from '../components/charts/IndicatorPicker'
import { PriceChart, type ChartIndicator, type Period, type PriceChartHandle } from '../components/charts/PriceChart'
import { RecordPanel } from '../components/charts/RecordPanel'
import { Pill, State } from '../components/ui'
import { CHART_INTERVALS, CHART_NOTE, DEFAULT_INDICATORS, DEFAULT_SYMBOL, INDICATOR_CATALOG, RECORD_HELP, type ChartInterval } from '../constants'
import { messageOf } from '../lib/errors'
import { formatNumber } from '../lib/recording'
import { useAsync } from '../lib/useAsync'

const SHOWN_SYMBOLS = 60
const NO_BARS: Bar[] = []
const isInterval = (v: string | null): v is ChartInterval => CHART_INTERVALS.some((i) => i.id === v)
export const defaultIndicators = (): ChartIndicator[] =>
  INDICATOR_CATALOG.filter((c) => DEFAULT_INDICATORS.includes(c.name)).map((c) => ({ name: c.name, params: [...c.params], pane: c.pane }))

/** Loads candles now and again every `poll` ms; keeps the last good candles if a reload fails. */
function useCandles(symbol: string, interval: ChartInterval, poll: number) {
  const [data, setData] = useState<Candles>()
  const [error, setError] = useState<string>()
  const [checked, setChecked] = useState<Date>()
  useEffect(() => {
    let live = true
    setData(undefined)
    setError(undefined)
    const load = () =>
      api
        .getCandles(symbol, interval)
        .then((c) => live && (setData(c), setError(undefined), setChecked(new Date())))
        .catch((e: unknown) => live && setError(messageOf(e)))
    void load()
    const timer = setInterval(load, poll)
    return () => {
      live = false
      clearInterval(timer)
    }
  }, [symbol, interval, poll])
  return { data, error, checked }
}

export function LiveCharts() {
  const [params, setParams] = useSearchParams()
  const symbol = params.get('s') ?? DEFAULT_SYMBOL
  const wanted = params.get('i')
  const interval: ChartInterval = isInterval(wanted) ? wanted : '1d'
  const poll = CHART_INTERVALS.find((i) => i.id === interval)!.poll
  const symbols = useAsync(() => api.getSymbols(), [])
  const candles = useCandles(symbol, interval, poll)
  const [find, setFind] = useState('')
  const [indicators, setIndicators] = useState(defaultIndicators)
  const [recording, setRecording] = useState(false)
  const [periods, setPeriods] = useState<Period[]>([])
  const [, setCalc] = useState(0)
  const chart = useRef<PriceChartHandle>(null)
  const onCalc = useCallback(() => setCalc((n) => n + 1), [])

  const choose = (next: { s?: string; i?: string }) => {
    setPeriods([])
    setParams({ s: next.s ?? symbol, i: next.i ?? interval })
  }
  const words = find.trim().toLowerCase()
  const list = symbols.data ?? []
  const matches = list.filter((s) => s.symbol === symbol || !words || `${s.symbol} ${s.name}`.toLowerCase().includes(words)).slice(0, SHOWN_SYMBOLS)
  const name = list.find((s) => s.symbol === symbol)?.name ?? symbol
  const bars = candles.data?.candles ?? NO_BARS
  const last = bars[bars.length - 1]
  const prev = bars[bars.length - 2]
  const change = last && prev ? (last.c / prev.c - 1) * 100 : undefined
  const addVisible = () => {
    const seen = chart.current!.visible()
    if (seen) setPeriods((p) => [...p, seen])
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>{name}</h1>
          <p className="muted">
            {last ? `${formatNumber(last.c)} ` : ''}
            {change !== undefined && <span className={change >= 0 ? 'gain' : 'loss'}>{`${change >= 0 ? '+' : ''}${change.toFixed(2)}%`}</span>}
          </p>
        </div>
        <div className="chart-status">
          {candles.data && <Pill kind={candles.data.live ? 'good' : 'warn'}>{candles.data.live ? 'Live' : 'Delayed'} · {candles.data.source}</Pill>}
          {candles.checked && <span className="muted small">Checked {candles.checked.toLocaleTimeString('en-IN', { hour12: false })}</span>}
        </div>
      </div>
      <div className="chart-tools">
        <input type="search" aria-label="Find a symbol" placeholder="Find a stock or index" value={find} onChange={(e) => setFind(e.target.value)} />
        <select aria-label="Symbol" value={symbol} onChange={(e) => choose({ s: e.target.value })}>
          {!list.some((s) => s.symbol === symbol) && <option value={symbol}>{symbol}</option>}
          {matches.map((s) => (
            <option key={s.symbol} value={s.symbol}>{`${s.name} (${s.symbol})`}</option>
          ))}
        </select>
        <div className="tabs" role="group" aria-label="Interval">
          {CHART_INTERVALS.map((i) => (
            <button key={i.id} type="button" className={i.id === interval ? 'tab on' : 'tab'} aria-pressed={i.id === interval} onClick={() => choose({ i: i.id })}>
              {i.label}
            </button>
          ))}
        </div>
        <button type="button" className={recording ? 'button primary' : 'button'} aria-pressed={recording} onClick={() => setRecording((r) => !r)}>
          {recording ? '● Recording' : 'Record'}
        </button>
        <button type="button" className="button" onClick={addVisible} disabled={!bars.length}>Add what is on screen</button>
      </div>
      <IndicatorPicker value={indicators} onChange={setIndicators} />
      {recording && <p className="page-note">{RECORD_HELP}</p>}
      {candles.error && <p className="error" role="alert">{candles.error}</p>}
      <PriceChart ref={chart} bars={bars} indicators={indicators} recording={recording} periods={periods} onSelect={(p) => setPeriods((all) => [...all, p])} onCalc={onCalc} />
      <p className="small muted">{CHART_NOTE}</p>
      <State loading={!candles.data && !candles.error} empty={false}>
        <RecordPanel
          symbol={symbol}
          interval={interval}
          bars={bars}
          reading={chart.current?.read() ?? { settings: [], results: {} }}
          periods={periods}
          onRemove={(n) => setPeriods((all) => all.filter((_, i) => i !== n))}
          onClear={() => setPeriods([])}
        />
      </State>
    </>
  )
}
