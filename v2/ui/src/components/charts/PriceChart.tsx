// A thin wrapper around KLineChart (open source, Apache-2.0): candles, the chosen indicators,
// and, in record mode, drag-to-select periods drawn as shaded bands.
import { forwardRef, useEffect, useImperativeHandle, useRef, useState, type PointerEvent } from 'react'
import { ActionType, dispose, init, type Chart, type Indicator, type KLineData } from 'klinecharts'
import type { Bar, IndicatorSetting } from '../../api/types'
import type { IndicatorResult } from '../../lib/recording'

export const MAIN_PANE = 'candle_pane'
export interface ChartIndicator {
  name: string
  params: number[]
  pane: 'main' | 'sub'
}
export interface Period {
  start: number
  end: number
}
export interface ChartReading {
  settings: IndicatorSetting[]
  results: Record<string, IndicatorResult>
}
export interface PriceChartHandle {
  /** Every shown indicator's settings, figure keys and values, aligned with the bars. */
  read(): ChartReading
  /** First and last bar time on screen. */
  visible(): Period | undefined
}
interface Props {
  bars: Bar[]
  indicators: ChartIndicator[]
  recording: boolean
  periods: Period[]
  onSelect: (period: Period) => void
  /** Called after indicator values are worked out, so tables can refresh. */
  onCalc: () => void
}

const toData = (b: Bar): KLineData => ({ timestamp: b.t, open: b.o, high: b.h, low: b.l, close: b.c, volume: b.v })
const paneOf = (i: ChartIndicator): string => (i.pane === 'main' ? MAIN_PANE : `pane_${i.name}`)
const STYLES = { candle: { bar: { upColor: '#0b6b4a', downColor: '#a83a16', noChangeColor: '#7a8089', upBorderColor: '#0b6b4a', downBorderColor: '#a83a16', upWickColor: '#0b6b4a', downWickColor: '#a83a16' } } }

export const PriceChart = forwardRef<PriceChartHandle, Props>(function PriceChart({ bars, indicators, recording, periods, onSelect, onCalc }, ref) {
  const box = useRef<HTMLDivElement>(null)
  const chart = useRef<Chart | null>(null)
  const shown = useRef<ChartIndicator[]>([])
  const [, setView] = useState(0)
  const [drag, setDrag] = useState<{ from: number; to: number }>()

  useEffect(() => {
    const c = init(box.current!, { styles: STYLES, timezone: 'Asia/Kolkata' })!
    chart.current = c
    const redraw = () => setView((v) => v + 1)
    c.subscribeAction(ActionType.OnVisibleRangeChange, redraw)
    redraw()
    const resize = () => c.resize()
    window.addEventListener('resize', resize)
    return () => {
      window.removeEventListener('resize', resize)
      dispose(box.current!)
      chart.current = null
      shown.current = []
    }
  }, [])

  useEffect(() => {
    chart.current!.applyNewData(bars.map(toData))
    onCalc()
  }, [bars, onCalc])

  const key = JSON.stringify(indicators)
  useEffect(() => {
    const c = chart.current!
    for (const old of shown.current) c.removeIndicator(paneOf(old), old.name)
    for (const i of indicators) c.createIndicator({ name: i.name, calcParams: i.params }, i.pane === 'main', { id: paneOf(i), height: 110 }, onCalc)
    shown.current = indicators
    onCalc()
    // The key holds every setting; the array itself changes identity on each render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, onCalc])

  useImperativeHandle(ref, () => ({
    read() {
      const settings: IndicatorSetting[] = []
      const results: Record<string, IndicatorResult> = {}
      for (const i of shown.current) {
        const found = chart.current!.getIndicatorByPaneId(paneOf(i), i.name) as Indicator | null
        if (!found) continue
        settings.push({ name: i.name, params: i.params, figures: found.figures.map((f) => f.key) })
        results[i.name] = found.result as IndicatorResult
      }
      return { settings, results }
    },
    visible() {
      const c = chart.current!
      const list = c.getDataList()
      const { from, to } = c.getVisibleRange()
      const first = list[Math.max(from, 0)]
      const last = list[Math.min(to, list.length) - 1]
      return first && last ? { start: first.timestamp, end: last.timestamp } : undefined
    },
  }))

  const xOf = (t: number): number | undefined => (chart.current?.convertToPixel({ timestamp: t }, { paneId: MAIN_PANE }) as { x?: number } | undefined)?.x
  const timeAt = (x: number): number | undefined => (chart.current!.convertFromPixel([{ x, y: 0 }], { paneId: MAIN_PANE }) as { timestamp?: number }[])[0]?.timestamp
  const offset = (e: PointerEvent<HTMLDivElement>) => e.clientX - e.currentTarget.getBoundingClientRect().left

  const down = (e: PointerEvent<HTMLDivElement>) => {
    const x = offset(e)
    setDrag({ from: x, to: x })
  }
  const move = (e: PointerEvent<HTMLDivElement>) => drag && setDrag({ ...drag, to: offset(e) })
  const up = () => {
    if (!drag) return
    setDrag(undefined)
    const [a, b] = [timeAt(drag.from), timeAt(drag.to)]
    if (a === undefined || b === undefined || a === b) return
    onSelect({ start: Math.min(a, b), end: Math.max(a, b) })
  }

  return (
    <div className="kchart-wrap">
      <div ref={box} className="kchart" data-testid="price-chart" />
      {periods.map((p, n) => {
        const [a, b] = [xOf(p.start), xOf(p.end)]
        return a !== undefined && b !== undefined ? (
          <div key={`${p.start}-${p.end}`} className="band" style={{ left: Math.min(a, b), width: Math.max(Math.abs(b - a), 2) }} aria-hidden="true">
            <span>{n + 1}</span>
          </div>
        ) : null
      })}
      {recording && (
        <div className="record-layer" data-testid="record-layer" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerLeave={up}>
          {drag && <div className="band drafting" style={{ left: Math.min(drag.from, drag.to), width: Math.abs(drag.to - drag.from) }} />}
        </div>
      )}
    </div>
  )
})
