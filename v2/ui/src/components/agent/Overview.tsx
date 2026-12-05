import { useState } from 'react'
import { api } from '../../api'
import type { AgentAccount, AgentCandidate, AgentClosedTrade, AgentMarket, AgentOpenTrade, AgentSnapshot } from '../../api/types'
import { exitName, num, signedRupees, structureName } from '../../lib/agent'
import { messageOf } from '../../lib/errors'
import { price, rupees, shortDay } from '../../lib/format'
import { Card, Pill } from '../ui'

const tone = (value: number): string => (value > 0 ? 'gain' : value < 0 ? 'loss' : 'flat')

export function Stat({ label, value, sub, className }: { label: string; value: string; sub?: string; className?: string }) {
  return (
    <div className="stat">
      <span className="muted small">{label}</span>
      <span className={`big num ${className ?? ''}`}>{value}</span>
      {sub && <span className="muted small">{sub}</span>}
    </div>
  )
}

export function Limit({ label, used, limit }: { label: string; used: number; limit: number }) {
  const share = limit > 0 ? Math.min(used / limit, 1) : 0
  return (
    <div className="limit">
      <div className="limit-head">
        <span>{label}</span>
        <span className="num muted small">
          {rupees(used)} of {rupees(limit)}
        </span>
      </div>
      <div className="meter" role="meter" aria-label={label} aria-valuemin={0} aria-valuemax={limit} aria-valuenow={used}>
        <div className={share >= 0.8 ? 'meter-fill hot' : 'meter-fill'} style={{ width: `${share * 100}%` }} />
      </div>
    </div>
  )
}

export function EquityLine({ daily, capital }: { daily: AgentAccount['daily']; capital: number }) {
  if (daily.length < 2) return <p className="muted small">The line starts after the second trading day.</p>
  const values = daily.map((d) => num(d.equity))
  const low = Math.min(...values, capital)
  const high = Math.max(...values, capital)
  const span = high - low || 1
  const x = (i: number) => (i / (daily.length - 1)) * 600
  const y = (v: number) => 110 - ((v - low) / span) * 100
  const path = values.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ')
  const last = values[values.length - 1]!
  return (
    <svg className="chart" viewBox="0 0 600 120" role="img" aria-label={`Paper account value from ${shortDay(daily[0]!.day)} to ${shortDay(daily[daily.length - 1]!.day)}: ${rupees(last)}`}>
      <line className="line-level" x1="0" x2="600" y1={y(capital)} y2={y(capital)} />
      <path className="line-price" d={path} />
    </svg>
  )
}

export function Parts({ candidate }: { candidate: AgentCandidate }) {
  return (
    <ul className="parts">
      {(candidate.parts ?? []).map((p) => (
        <li key={p.name}>
          <div className="limit-head">
            <span className="strong">{p.name}</span>
            <span className="num">
              {p.points.toFixed(1)} / {p.most}
            </span>
          </div>
          <div className="meter">
            <div className="meter-fill" style={{ width: `${(p.points / p.most) * 100}%` }} />
          </div>
          <span className="muted small">{p.detail}</span>
        </li>
      ))}
    </ul>
  )
}

export function OpenTrade({ trade }: { trade: AgentOpenTrade }) {
  const pnl = num(trade.unrealised)
  return (
    <article className="card trade">
      <div className="idea-head">
        <span className="idea-name">{structureName(trade.structure)}</span>
        <Pill kind="accent">Expiry {shortDay(trade.expiry)}</Pill>
        {trade.conviction && <Pill kind="neutral">Conviction {trade.conviction.score}</Pill>}
        <span className={`num strong ${tone(pnl)}`}>{signedRupees(pnl)}</span>
      </div>
      <p className="small">
        {trade.legs.map((l, i) => (
          <span key={i}>
            {i > 0 && ', then '}
            {l.side === 'buy' ? 'Bought' : 'Sold'} {l.lots} lot {l.strike} {l.type}
          </span>
        ))}{' '}
        · {trade.lotSize} per lot · opened {shortDay(trade.opened)}
      </p>
      <div className="trade-numbers">
        <Stat label="Credit" value={price(num(trade.credit))} sub={`now ${price(num(trade.now))}`} />
        <Stat label="Take profit at" value={price(num(trade.targetAt))} />
        <Stat label="Stop at" value={price(num(trade.stopAt))} />
        <Stat label="Most it can make" value={rupees(num(trade.maxProfit))} />
        <Stat label="Most it can lose" value={rupees(num(trade.maxLoss))} className="loss" />
      </div>
      {trade.conviction && (
        <details>
          <summary>Why it chose this trade</summary>
          <Parts candidate={trade.conviction} />
        </details>
      )}
    </article>
  )
}

export function ClosedTable({ closed }: { closed: AgentClosedTrade[] }) {
  if (!closed.length) return <p className="muted">No closed trades yet.</p>
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Trade</th>
            <th>Opened</th>
            <th>Closed</th>
            <th>Why it closed</th>
            <th className="right">Conviction</th>
            <th className="right">Costs</th>
            <th className="right">Net</th>
          </tr>
        </thead>
        <tbody>
          {closed.map((c) => (
            <tr key={c.id}>
              <td>
                {structureName(c.structure)} <span className="muted small">{c.label}</span>
              </td>
              <td>{shortDay(c.opened)}</td>
              <td>{shortDay(c.closed)}</td>
              <td>{c.reasons.map(exitName).join(', ')}</td>
              <td className="right num">{c.conviction ?? '–'}</td>
              <td className="right num">{rupees(num(c.costs))}</td>
              <td className={`right num ${tone(num(c.net))}`}>{signedRupees(num(c.net))}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function MarketCard({ market }: { market: AgentMarket | null | undefined }) {
  if (!market) return null
  return (
    <Card title={`Market at the close, ${shortDay(market.day)}`}>
      <div className="trade-numbers">
        <Stat label="Nifty forward" value={Math.round(market.forward).toLocaleString('en-IN')} sub={`expiry ${shortDay(market.expiry)}`} />
        <Stat label="ATM implied volatility" value={`${(market.atmIv * 100).toFixed(1)}%`} />
        <Stat label="Expected move to expiry" value={`±${(market.expectedMovePct * 100).toFixed(1)}%`} />
        <Stat label="Biggest put OI" value={market.putWall ?? '–'} sub="support writers defend" />
        <Stat label="Biggest call OI" value={market.callWall ?? '–'} sub="resistance writers defend" />
        <Stat label="Put/call OI" value={market.putCallRatio === null ? '–' : market.putCallRatio.toFixed(2)} />
      </div>
    </Card>
  )
}

export function KillSwitch({ on, onChange }: { on: boolean; onChange: () => void }) {
  const [token, setToken] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string>()
  async function flip() {
    setBusy(true)
    setError(undefined)
    try {
      await api.setKillSwitch(!on, token || undefined)
      setToken('')
      onChange()
    } catch (e) {
      setError(messageOf(e))
    } finally {
      setBusy(false)
    }
  }
  return (
    <Card title="Kill switch" aside={<Pill kind={on ? 'bad' : 'good'}>{on ? 'On: no new trades' : 'Off: may trade'}</Pill>}>
      <p className="muted small">On stops new trades from that day’s close. Open trades still close by their rules. Anyone may switch it on; only the owner can switch it off.</p>
      {on && (
        <label className="field">
          <span>Owner token</span>
          <input type="password" value={token} onChange={(e) => setToken(e.target.value)} autoComplete="off" />
        </label>
      )}
      <div className="actions">
        <button type="button" className="button" disabled={busy} onClick={flip}>
          {on ? 'Allow new trades' : 'Stop new trades'}
        </button>
      </div>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </Card>
  )
}

export function Overview({ snapshot, onChange }: { snapshot: AgentSnapshot; onChange: () => void }) {
  const a = snapshot.account!
  const capital = num(a.capital)
  const pnl = num(a.equity) - capital
  return (
    <>
      <div className="stats">
        <Stat label="Paper account" value={rupees(num(a.equity))} sub={`started with ${rupees(capital)}`} />
        <Stat label="Profit or loss" value={signedRupees(pnl)} className={tone(pnl)} sub={`${((pnl / capital) * 100).toFixed(2)}%`} />
        <Stat label="Realised" value={signedRupees(num(a.realised))} sub={`${a.trades} trades, ${a.wins} won`} />
        <Stat label="Open trades now" value={signedRupees(num(a.unrealised))} sub={`can lose at most ${rupees(num(a.openMaxLoss))}`} />
        <Stat label="Worst week" value={signedRupees(num(a.worstWeek))} sub={`deepest drawdown ${a.maxDrawdownPct}%`} />
      </div>
      <Card title="Account value">
        <EquityLine daily={a.daily} capital={capital} />
      </Card>
      <div className="grid two">
        <Card title="Limits (AGENTS.md)" aside={a.limitHit ? <Pill kind="bad">A loss limit is hit</Pill> : <Pill kind="good">Inside every limit</Pill>}>
          <Limit label="Loss this week" used={num(a.weekLoss)} limit={num(a.weekLimit)} />
          <Limit label="Drawdown this month" used={num(a.monthDrawdown)} limit={num(a.monthLimit)} />
          <Limit label="Worst case of open trades" used={num(a.openMaxLoss)} limit={num(a.remainingBudget)} />
          <Limit label="Margin used" used={num(a.marginUsed)} limit={num(a.marginLimit)} />
        </Card>
        <KillSwitch on={snapshot.killSwitch} onChange={onChange} />
      </div>
      <Card title={`Open trades (${snapshot.open?.length ?? 0})`}>
        {snapshot.open?.length ? snapshot.open.map((t) => <OpenTrade key={t.id} trade={t} />) : <p className="muted">Nothing open.</p>}
      </Card>
      <MarketCard market={snapshot.market} />
      <Card title="Closed trades">
        <ClosedTable closed={snapshot.closed ?? []} />
      </Card>
    </>
  )
}
