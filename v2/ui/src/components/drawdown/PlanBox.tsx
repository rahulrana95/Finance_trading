import type { Screen, ScreenRow } from '../../api/types'
import { NO_STOP_NOTE, PLAN_CAPITAL, PLAN_REVIEW_MONTHS, PLAN_SELL_PCT, type Verdict } from '../../constants'
import { price, rupees, whole } from '../../lib/format'
import { meterOf, planOf } from '../../lib/verdict'

/** What to do with this stock: the buy plan, what would make it a Buy, or why not. */
export function PlanBox({ screen, row, verdict }: { screen: Screen; row: ScreenRow; verdict: Verdict }) {
  if (verdict === 'buy') {
    const plan = planOf(row.lastPrice)
    return (
      <div className="plan" aria-label="Suggested plan">
        <h4>Suggested plan · {rupees(plan.total)} (5% of {rupees(PLAN_CAPITAL)})</h4>
        <ol>
          {plan.steps.map((s, i) => (
            <li key={s.dropPct}>
              {i === 0 ? `Buy ${rupees(s.amount)} now at about ${price(s.price)}` : `Buy ${rupees(s.amount)} more if it falls to ${price(s.price)} (−${s.dropPct}%)`}
            </li>
          ))}
          <li>Sell at +{PLAN_SELL_PCT}% from your average price (about {price(plan.sellAt)} if all three fill), or review after {PLAN_REVIEW_MONTHS} months</li>
        </ol>
        <p className="muted small">{NO_STOP_NOTE}</p>
      </div>
    )
  }
  const meter = meterOf(screen)
  if (verdict === 'watch')
    return (
      <div className="plan">
        <h4>Becomes a Buy when</h4>
        <p>
          Nifty falls to about <b>{meter ? whole(meter.buyAt) : '15% below its high'}</b> (15% below its 1-year high{meter ? `; today ${whole(meter.close)}` : ''}) while this
          stock stays 25% or more below its own high.
        </p>
      </div>
    )
  return (
    <div className="plan">
      <h4>Why not</h4>
      <p>{row.quality.passes ? 'It has not fallen 25% yet.' : `${row.quality.reasons[0] ?? 'The business is not steady'}. Only steady, growing businesses become a Buy.`}</p>
    </div>
  )
}
