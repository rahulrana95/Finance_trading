import { api } from '../../api'
import type { Screen, ScreenRow } from '../../api/types'
import { MARKET_SYMBOL, type Verdict } from '../../constants'
import { cellOf, rowOdds } from '../../lib/screen'
import { useAsync } from '../../lib/useAsync'
import type { Score } from '../../lib/verdict'
import { State } from '../ui'
import { EvidenceList } from './EvidenceList'
import { NiftyMove } from './NiftyMove'
import { PlanBox } from './PlanBox'
import { RecoveryTable } from './RecoveryTable'
import { StockChart } from './StockChart'
import { WhyBox } from './WhyBox'
import { BounceBox } from './BounceBox'
import { levelsOf, turnOf } from '../../lib/levels'

const MARKET_WORDS = { deep: 'in a deep market fall', down: 'while the market was in a fall', fine: 'while the market was fine' } as const
const pctOf = (value: number | undefined): string => (value === undefined ? '–' : `${value.toFixed(0)}%`)

/** Everything about one stock, opened below its row: chart, odds, plan, evidence and history. */
export function StockPanel({ screen, row, verdict, score, indexNames = [] }: { screen: Screen; row: ScreenRow; verdict: Verdict; score: Score; indexNames?: string[] }) {
  const prices = useAsync(() => Promise.all([api.getPrices(row.symbol), api.getPrices(MARKET_SYMBOL)]), [row.symbol])
  const odds = rowOdds(screen, row)
  const [stock, nifty] = prices.data ?? [[], []]
  const levels = levelsOf(stock)
  const group = row.quality.passes ? 'steady businesses' : 'all stocks'
  return (
    <div className="panel" aria-label={`Details for ${row.name}`}>
      <p className="index-tags small" aria-label="NSE indices">
        {indexNames.length ? indexNames.map((n) => <span key={n} className="tag">{n}</span>) : <span className="muted">Not in any of the NSE indices tracked</span>}
      </p>
      <State loading={prices.loading} error={prices.error}>
        <StockChart name={row.name} stock={stock} nifty={nifty} levels={levels} />
        <BounceBox row={row} odds={odds} levels={levels} turn={turnOf(stock)} />
      </State>
      <WhyBox row={row} />
      <div className="odds-strip">
        <div><span className="muted small">Rose 10% within 3 months</span><b>{pctOf(cellOf(odds, 10, 3)?.pct)}</b></div>
        <div><span className="muted small">Rose 20% within 6 months</span><b>{pctOf(cellOf(odds, 20, 6)?.pct)}</b></div>
        <div><span className="muted small">Rose 20% within a year</span><b>{score.pct}%</b><span className="muted small">likely {score.low}–{score.high}%</span></div>
        <div><span className="muted small">Fell another 20% first</span><b>{pctOf(odds?.fellFurtherPct)}</b></div>
      </div>
      <div className="panel-cols">
        <div>
          <PlanBox screen={screen} row={row} verdict={verdict} />
          <h4>Why this score</h4>
          <EvidenceList items={row.evidence} />
        </div>
        <div>
          <h4>All stocks that fell {row.level}%+ {MARKET_WORDS[screen.market]} ({group})</h4>
          <RecoveryTable label="Similar falls" rows={odds?.recovery ?? []} />
          <h4>{row.name}: its own falls of {row.level}%+</h4>
          <RecoveryTable label="Its own falls" rows={row.ownRecovery} />
          <h4>How it moves with Nifty</h4>
          {prices.data && <NiftyMove stock={stock} nifty={nifty} />}
        </div>
      </div>
    </div>
  )
}
