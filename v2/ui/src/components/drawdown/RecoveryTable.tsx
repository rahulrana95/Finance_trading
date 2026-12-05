import type { Recovery } from '../../api/types'
import { months } from '../../lib/format'

/** Falls in the last 3, 5 and 10 years: how many got back to the old high, and how fast. */
export function RecoveryTable({ label, rows }: { label: string; rows: Recovery[] }) {
  if (!rows.some((r) => r.times)) return <p className="muted small">No earlier fall of this size.</p>
  return (
    <div className="table-wrap">
      <table className="mini" aria-label={label}>
        <thead>
          <tr>
            <th>Period</th><th className="right">Falls</th><th className="right">Back to old high</th><th className="right">Not back yet</th>
            <th className="right">Average time</th><th className="right">Fastest</th><th className="right">Slowest</th><th className="right">Rose 20% in a year</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.years}>
              <td>Last {r.years} years</td>
              <td className="right">{r.times}</td>
              <td className="right">{r.back} of {r.times}</td>
              <td className="right">{r.times - r.back}</td>
              <td className="right">{months(r.avgMonths)}</td>
              <td className="right">{months(r.fastestMonths)}</td>
              <td className="right">{months(r.slowestMonths)}</td>
              <td className="right">{r.rose20Pct === null ? '–' : `${r.rose20Pct.toFixed(0)}%`}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
