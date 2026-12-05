import type { MarketPoint, Signal } from '../../api/types'
import { linePath, scaleY } from '../../lib/chart'
import { deepSpans, pointIndex } from '../../lib/signals'

const W = 800
const H = 220

/** Nifty over time, deep market falls shaded, and a dot for each day with past signals. */
export function MarketChart({ series, signals, selected }: { series: MarketPoint[]; signals: Signal[]; selected?: string }) {
  if (series.length < 2) return <p className="muted">Not enough market history to draw.</p>
  const closes = series.map((p) => p.close)
  const lo = Math.min(...closes)
  const hi = Math.max(...closes)
  const x = (i: number) => (i / (series.length - 1)) * W
  const days = [...new Set(signals.map((s) => s.day))]
  return (
    <figure className="figure">
      <svg className="chart" role="img" aria-label="Nifty with deep market falls shaded and past signals marked" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none">
        {deepSpans(series).map((s) => (
          <rect key={s.from} className="chart-band" x={x(s.from)} y={0} width={Math.max(x(s.to) - x(s.from), 8)} height={H} />
        ))}
        <path className="line-price" vectorEffect="non-scaling-stroke" d={linePath(closes, lo, hi, W, H)} fill="none" />
        {days.map((d) => {
          const i = pointIndex(series, d)
          return <circle key={d} className={d === selected ? 'chart-dot on' : 'chart-dot'} cx={x(i)} cy={scaleY(closes[i] as number, lo, hi, H)} r={d === selected ? 5 : 3} />
        })}
      </svg>
      <figcaption className="muted small">
        {series[0]?.day.slice(0, 4)} to {series[series.length - 1]?.day.slice(0, 4)}. Shaded: Nifty 15% or more below its 1-year high. Dots: days with past signals.
      </figcaption>
    </figure>
  )
}
