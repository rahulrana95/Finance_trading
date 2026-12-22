// Plain functions over the options agent's snapshot: labels, the learning tables and the
// answers the Ask tab gives. No language model: every answer is read from the snapshot.
import type { AgentClosedTrade, AgentDecision, AgentSnapshot } from '../api/types'
import { AGENT_RUNS_IST, CONVICTION_BANDS, DECISION_LABEL, EXIT_LABEL, STRUCTURE_LABEL } from '../constants'
import { rupees, shortDay } from './format'

export const num = (text: string): number => Number(text)
export const structureName = (s: string): string => STRUCTURE_LABEL[s] ?? s
export const decisionName = (k: string): string => DECISION_LABEL[k] ?? k
export const exitName = (r: string): string => EXIT_LABEL[r] ?? r
export const signedRupees = (value: number): string => `${value >= 0 ? '+' : '−'}${rupees(Math.abs(value))}`

export interface Band {
  label: string
  trades: number
  wins: number
  net: number
}

/** Closed trades grouped by the conviction they were opened with. */
export function bands(closed: AgentClosedTrade[]): Band[] {
  return CONVICTION_BANDS.map(([low, high]) => {
    const inside = closed.filter((c) => c.conviction !== null && c.conviction >= low && c.conviction < high)
    return {
      label: high > 100 ? `${low}+` : `${low}–${high - 1}`,
      trades: inside.length,
      wins: inside.filter((c) => num(c.net) > 0).length,
      net: inside.reduce((sum, c) => sum + num(c.net), 0),
    }
  })
}

export interface ExitCount {
  reason: string
  trades: number
  net: number
}

/** How trades ended, most common first. */
export function exits(closed: AgentClosedTrade[]): ExitCount[] {
  const found = new Map<string, ExitCount>()
  for (const c of closed) {
    const reason = c.reasons[0] ?? 'unknown'
    const row = found.get(reason) ?? { reason, trades: 0, net: 0 }
    row.trades += 1
    row.net += num(c.net)
    found.set(reason, row)
  }
  return [...found.values()].sort((a, b) => b.trades - a.trades)
}

export interface PartLesson {
  name: string
  wins: number | null
  losses: number | null
}

/** For each part of the score: its average share of full marks in winning and in losing trades. */
export function partLessons(closed: AgentClosedTrade[], decisions: AgentDecision[]): PartLesson[] {
  const shares = new Map<string, { wins: number[]; losses: number[] }>()
  for (const c of closed) {
    const chosen = decisions.find((d) => d.day === c.opened && d.kind === 'opened')?.chosen
    if (!chosen?.parts || chosen.label !== c.label) continue
    for (const p of chosen.parts) {
      const row = shares.get(p.name) ?? { wins: [], losses: [] }
      ;(num(c.net) > 0 ? row.wins : row.losses).push(p.points / p.most)
      shares.set(p.name, row)
    }
  }
  const mean = (xs: number[]): number | null => (xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null)
  return [...shares].map(([name, row]) => ({ name, wins: mean(row.wins), losses: mean(row.losses) }))
}

const TOPICS: [RegExp, (s: AgentSnapshot) => string][] = [
  [/kill|switch|pause/, (s) => (s.killSwitch ? 'The kill switch is on: the agent opens no new trades. Open trades still follow their exits.' : 'The kill switch is off: the agent may open one new trade a day if one passes every check.')],
  [/when|run|schedule|time/, () => `It reads NSE’s F&O file each weekday evening, at ${AGENT_RUNS_IST}, and decides at that day’s closing prices.`],
  [/why|today|no trade|skip/, whyToday],
  [/open|position|holding/, openNow],
  [/market|\boi\b|pcr|wall|\biv\b|nifty/, marketNow],
  [/worst|biggest|loss|mistake/, worst],
  [/how|doing|profit|p&l|pnl|result|money/, howItIsDoing],
]

/** The Ask tab: a fixed set of questions, matched by keywords, answered from the snapshot. */
export function answer(question: string, s: AgentSnapshot): string {
  const words = question.toLowerCase()
  if (s.status !== 'running') return notStarted(s)
  const topic = TOPICS.find(([pattern]) => pattern.test(words))
  return topic ? topic[1](s) : 'I can answer: how it is doing, why it did or did not trade today, what is open, what the market says, the worst trade, the kill switch, and when it runs.'
}

function notStarted(s: AgentSnapshot): string {
  const start = s.startDay ? ` Its first trading day is ${shortDay(s.startDay)}.` : ''
  return `The agent has no trading day yet.${start} It runs at ${AGENT_RUNS_IST}.`
}

function howItIsDoing(s: AgentSnapshot): string {
  const a = s.account!
  const pnl = num(a.equity) - num(a.capital)
  return `Since ${shortDay(s.startDay!)}: ${signedRupees(pnl)} on ${rupees(num(a.capital))} paper capital (realised ${signedRupees(num(a.realised))}, open ${signedRupees(num(a.unrealised))}). ${a.trades} closed trades, ${a.wins} won. Risk next to it: worst week ${signedRupees(num(a.worstWeek))}, deepest drawdown ${a.maxDrawdownPct}%, and the open trades can lose at most ${rupees(num(a.openMaxLoss))}. Past paper results are not a promise.`
}

function whyToday(s: AgentSnapshot): string {
  const d = s.decisions?.[0]
  if (!d) return 'No decision yet.'
  const detail = d.kind === 'blocked' ? ` The rule check said: ${d.details.join('; ')}.` : ''
  return `${shortDay(d.day)}: ${decisionName(d.kind)}. ${d.reason || d.details.join('; ')}.${detail}`
}

function openNow(s: AgentSnapshot): string {
  const open = s.open ?? []
  if (!open.length) return 'Nothing is open.'
  const lines = open.map((t) => `${structureName(t.structure)} ${t.label}, expiry ${shortDay(t.expiry)}: ${signedRupees(num(t.unrealised))} now, can lose at most ${rupees(num(t.maxLoss))}`)
  return `${open.length} open: ${lines.join('; ')}.`
}

function marketNow(s: AgentSnapshot): string {
  const m = s.market
  if (!m) return 'No market reading yet.'
  const walls = [m.putWall && `biggest put OI at ${m.putWall}`, m.callWall && `biggest call OI at ${m.callWall}`].filter(Boolean).join(', ')
  const pcr = m.putCallRatio === null ? '' : `, put/call OI ratio ${m.putCallRatio.toFixed(2)}`
  return `On ${shortDay(m.day)} for the ${shortDay(m.expiry)} expiry: Nifty forward ${Math.round(m.forward)}, ATM IV ${(m.atmIv * 100).toFixed(1)}%, expected move ±${(m.expectedMovePct * 100).toFixed(1)}%; ${walls}${pcr}.`
}

function worst(s: AgentSnapshot): string {
  const closed = s.closed ?? []
  if (!closed.length) return 'No closed trades yet.'
  const w = closed.reduce((a, b) => (num(b.net) < num(a.net) ? b : a))
  return `${structureName(w.structure)} ${w.label}, ${shortDay(w.opened)} to ${shortDay(w.closed)}: ${signedRupees(num(w.net))} after ${rupees(num(w.costs))} costs, closed by ${w.reasons.map(exitName).join(' and ')}.`
}
