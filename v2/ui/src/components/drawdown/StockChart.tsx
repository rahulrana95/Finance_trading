import { useState, type MouseEvent } from 'react'
import type { DayClose } from '../../api/types'
import { closeOn, episodes } from '../../lib/episodes'
import type { Levels } from '../../lib/levels'
import { LEVEL_LOOKBACK_DAYS } from '../../constants'
import { months, price, shortDay, whole } from '../../lib/format'

const W = 1000
const H = 260
const PAD = 14
const AXIS = 14
const LABEL_ROWS = 4

/**
 * The stock and Nifty, both starting at ₹100 on a log scale, with every recovery shaded: green
 * from the low of a 20%+ fall to the day it got back to its old high, red while it is not back.
 */
export function StockChart({ name, stock, nifty, levels = null }: { name: string; stock: DayClose[]; nifty: DayClose[]; levels?: Levels | null }) {
  const [hover, setHover] = useState<number>()
  const first = stock[0]
  const last = stock[stock.length - 1]
  if (!first || !last || stock.length < 2) return <p className="muted">No price history to draw.</p>
  const sIdx = stock.map((c) => (c.close / first.close) * 100)
  const nIdx = nifty.length ? stock.map((c) => (closeOn(nifty, c.day) / closeOn(nifty, first.day)) * 100) : []
  const logs = [...sIdx, ...nIdx].map(Math.log)
  const lo = Math.min(...logs)
  const hi = Math.max(...logs)
  const t0 = Date.parse(first.day)
  const span = Date.parse(last.day) - t0
  const x = (day: string) => PAD + ((Date.parse(day) - t0) / span) * (W - 2 * PAD)
  const y = (v: number) => H - PAD - AXIS - ((Math.log(v) - lo) / (hi - lo || 1)) * (H - 2 * PAD - AXIS)
  const path = (values: number[]) => values.map((v, i) => `${i ? 'L' : 'M'}${x((stock[i] as DayClose).day).toFixed(1)} ${y(v).toFixed(1)}`).join(' ')
  const falls = episodes(stock)
  const years: number[] = []
  for (let yr = new Date(t0).getUTCFullYear() + 1; yr <= new Date(last.day).getUTCFullYear(); yr++) years.push(yr)
  const since = first.day.slice(0, 4)
  const nNow = nIdx[nIdx.length - 1]
  const onMove = (e: MouseEvent<SVGSVGElement>) => {
    const box = e.currentTarget.getBoundingClientRect()
    if (!box.width) return
    const at = t0 + (((e.clientX - box.left) / box.width) * W - PAD) / (W - 2 * PAD) * span
    let best = 0
    stock.forEach((c, i) => {
      if (Math.abs(Date.parse(c.day) - at) < Math.abs(Date.parse((stock[best] as DayClose).day) - at)) best = i
    })
    setHover(best)
  }
  const tip = hover === undefined ? undefined : (stock[hover] as DayClose)
  const tipX = tip ? x(tip.day) : 0
  return (
    <figure className="figure">
      <svg className="stock-chart" role="img" aria-label={`${name} against Nifty since ${since}, recovery periods shaded`} viewBox={`0 0 ${W} ${H}`} onMouseMove={onMove} onMouseLeave={() => setHover(undefined)}>
        {falls.map((e) => (
          <rect key={e.peak} className={e.back ? 'band-back' : 'band-open'} x={x(e.low)} y={PAD} width={Math.max(x(e.back ?? last.day) - x(e.low), 3)} height={H - 2 * PAD - AXIS} />
        ))}
        {levels &&
          [...levels.supports.map((z) => ['level-support', z] as const), ...levels.resistances.map((z) => ['level-resist', z] as const)].map(([cls, z]) => {
            const from = x((stock[Math.max(0, stock.length - LEVEL_LOOKBACK_DAYS)] as DayClose).day)
            const ly = y((z.price / first.close) * 100)
            return <line key={`${cls}${z.price}`} className={cls} x1={from} x2={W - PAD} y1={ly} y2={ly} />
          })}
        {nIdx.length > 0 && <path className="line-nifty" d={path(nIdx)} />}
        <path className="line-stock" d={path(sIdx)} />
        <circle className="chart-dot on" cx={x(last.day)} cy={y(sIdx[sIdx.length - 1] as number)} r={5} />
        {falls.map((e, i) => {
          const right = x(e.low) > W - 140
          return (
            <text key={e.peak} className="band-label" x={right ? x(e.back ?? last.day) - 3 : x(e.low) + 3} y={PAD + 13 + (i % LABEL_ROWS) * 14} textAnchor={right ? 'end' : 'start'}>
              {e.back ? `−${e.depthPct.toFixed(0)}% → ${months(e.lowToBackMonths)}` : `−${e.depthPct.toFixed(0)}% · not back`}
            </text>
          )
        })}
        {tip && <line className="hover-line" x1={tipX} x2={tipX} y1={PAD} y2={H - PAD - AXIS} />}
        {tip && <circle className="chart-dot" cx={tipX} cy={y(sIdx[hover as number] as number)} r={4} />}
        {tip && nIdx.length > 0 && <circle className="chart-dot nifty" cx={tipX} cy={y(nIdx[hover as number] as number)} r={4} />}
        {years.map((yr) => (
          <text key={yr} className="axis-label" x={x(`${yr}-01-01`)} y={H - 2} textAnchor="middle">{yr}</text>
        ))}
      </svg>
      {tip && (
        <div className="chart-tip" role="status" style={{ left: `${(tipX / W) * 100}%` }} data-right={tipX > W / 2 ? '' : undefined}>
          <b>{shortDay(tip.day)}</b>
          <span><i className="sw sw-stock" />{name} {price(tip.close)} (₹100 → ₹{Math.round(sIdx[hover as number] as number)})</span>
          {nIdx.length > 0 && <span><i className="sw sw-nifty" />Nifty {whole(closeOn(nifty, tip.day))} (₹100 → ₹{Math.round(nIdx[hover as number] as number)})</span>}
        </div>
      )}
      <figcaption className="legend">
        <span><i className="sw sw-stock" />{name}: ₹100 in {since} is ₹{Math.round(sIdx[sIdx.length - 1] as number)} now</span>
        {nNow !== undefined && <span><i className="sw sw-nifty" />Nifty: ₹100 in {since} is ₹{Math.round(nNow)} now</span>}
        <span><i className="sw sw-back" />Recovery: from the low of a 20%+ fall to the day it got back to its old high (label: fall size → time from low to old high)</span>
        <span><i className="sw sw-open" />From the low, not back yet</span>
        {levels && (levels.supports.length > 0 || levels.resistances.length > 0) && (
          <span><i className="sw sw-support" />Support / <i className="sw sw-resist" />resistance, last 2 years</span>
        )}
        <span><i className="sw sw-dot" />Today {price(last.close)} (last daily close)</span>
      </figcaption>
    </figure>
  )
}

