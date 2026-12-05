import { api } from '../../api'
import type { Signal } from '../../api/types'
import { linePath, scaleY } from '../../lib/chart'
import { price } from '../../lib/format'
import { addDays, rise } from '../../lib/signals'
import { useAsync } from '../../lib/useAsync'
import { State } from '../ui'

const W = 800
const H = 220

/** One past signal: three months before, the buy day marked, the year after shaded, and the +20% line. */
export function SignalChart({ signal }: { signal: Signal }) {
  const { data, error, loading } = useAsync(() => api.getPrices(signal.symbol, addDays(signal.day, -90), addDays(signal.day, 370)), [signal.symbol, signal.day])
  const points = data ?? []
  const closes = points.map((p) => p.close)
  const target = signal.price * 1.2
  const lo = Math.min(...closes, signal.price)
  const hi = Math.max(...closes, target)
  const x = (i: number) => (i / Math.max(points.length - 1, 1)) * W
  const buy = Math.max(points.findIndex((p) => p.day >= signal.day), 0)
  return (
    <figure className="figure" aria-label={`Chart for ${signal.name}`}>
      <h3>{signal.name}, bought {signal.day} at {price(signal.price)}</h3>
      <State loading={loading} error={error} empty={!loading && points.length < 2 && 'No prices to draw.'}>
        <svg className="chart" role="img" aria-label={`${signal.name} price around the signal`} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none">
          <rect className="chart-window" x={x(buy)} y={0} width={W - x(buy)} height={H} />
          <line className="chart-target" vectorEffect="non-scaling-stroke" x1={0} x2={W} y1={scaleY(target, lo, hi, H)} y2={scaleY(target, lo, hi, H)} />
          <path className="line-price" vectorEffect="non-scaling-stroke" d={linePath(closes, lo, hi, W, H)} fill="none" />
          <circle className="chart-dot on" cx={x(buy)} cy={scaleY(signal.price, lo, hi, H)} r={5} />
        </svg>
        <figcaption className="muted small">
          Dot: the buy. Dashed line: +20% ({price(target)}). Shaded: the year after. Rose {rise(signal.best[1])} within 3 months, {rise(signal.best[2])} within 6 and {rise(signal.best[3])} within a year; the lowest point in that year was {rise(signal.worst12m)}.
        </figcaption>
      </State>
    </figure>
  )
}
