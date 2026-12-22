import type { Screen } from '../../api/types'
import { BASKET_PER_INDUSTRY, BASKET_SIZE, PLAN_STEPS } from '../../constants'
import { price, rupees } from '../../lib/format'
import { basketOf, planOf, rank } from '../../lib/verdict'

/** Up to ten Buys, at most two per industry, with the first third of each plan. */
export function Basket({ screen }: { screen: Screen }) {
  const picks = basketOf(rank(screen))
  if (!picks.length)
    return (
      <section className="card">
        <h2>Suggested basket</h2>
        <p>No Buy today, so the basket is empty. It fills when Nifty is 15% or more below its high and steady businesses are down 25% or more.</p>
      </section>
    )
  const plan = planOf(1)
  const third = plan.total / PLAN_STEPS.length
  return (
    <section className="card">
      <h2>Suggested basket ({picks.length})</h2>
      <p className="muted small">
        The best Buys, at most {BASKET_PER_INDUSTRY} per industry and {BASKET_SIZE} in all. Each gets up to {rupees(plan.total)}, bought in thirds; the first third now is{' '}
        {rupees(third)}, so {rupees(third * picks.length)} now and at most {rupees(plan.total * picks.length)} in all.
      </p>
      <div className="table-wrap">
        <table aria-label="Suggested basket">
          <thead>
            <tr><th>Stock</th><th>Industry</th><th className="right">Down</th><th className="right">Price</th><th className="right">Score</th><th className="right">Buy now</th></tr>
          </thead>
          <tbody>
            {picks.map(({ row, score }) => (
              <tr key={row.symbol}>
                <td className="strong">{row.name}</td>
                <td>{row.industry}</td>
                <td className="right loss">▼ {row.belowPct.toFixed(1)}%</td>
                <td className="right num">{price(row.lastPrice)}</td>
                <td className="right">{score.pct}</td>
                <td className="right">{rupees(third)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
