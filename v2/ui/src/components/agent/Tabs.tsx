import { useState } from 'react'
import type { AgentDecision, AgentSnapshot } from '../../api/types'
import { AGENT_LEARNING_NOTE, AGENT_QUESTIONS, AGENT_RUNS_IST, MIN_TRADES_TO_JUDGE } from '../../constants'
import { answer, bands, decisionName, exitName, exits, num, partLessons, signedRupees, structureName } from '../../lib/agent'
import { dateTime, rupees, shortDay } from '../../lib/format'
import { Card, Pill } from '../ui'
import { Parts } from './Overview'

const KIND_PILL = { opened: 'good', blocked: 'warn', no_action: 'neutral' } as const
const share = (value: number | null): string => (value === null ? '–' : `${Math.round(value * 100)}%`)

export function DecisionItem({ decision }: { decision: AgentDecision }) {
  const masked = Object.entries(decision.masked)
  return (
    <li className="decision">
      <details>
        <summary>
          <span className="strong">{shortDay(decision.day)}</span> <Pill kind={KIND_PILL[decision.kind]}>{decisionName(decision.kind)}</Pill>{' '}
          <span className="muted small">{decision.reason || decision.details.join('; ')}</span>
        </summary>
        {decision.kind === 'blocked' && <p className="note small">Rule check: {decision.details.join('; ')}</p>}
        {masked.length > 0 && (
          <p className="small">
            Set aside before scoring: {masked.map(([why, n]) => `${n} with ${why}`).join(', ')}.
          </p>
        )}
        {decision.chosen && (
          <>
            <p className="small">
              Chosen: {structureName(decision.chosen.structure)} {decision.chosen.label}, conviction {decision.chosen.score}, credit ₹{decision.chosen.credit}, can lose at most {rupees(num(decision.chosen.maxLoss))}
            </p>
            <Parts candidate={decision.chosen} />
          </>
        )}
        {decision.candidates.length > 0 && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Candidate</th>
                  <th className="right">Delta</th>
                  <th className="right">Credit</th>
                  <th className="right">Max loss</th>
                  <th className="right">Conviction</th>
                </tr>
              </thead>
              <tbody>
                {decision.candidates.map((c) => (
                  <tr key={`${c.structure}-${c.label}-${c.width}`}>
                    <td>
                      {structureName(c.structure)} <span className="muted small">{c.label}</span>
                    </td>
                    <td className="right num">{c.shortDelta}</td>
                    <td className="right num">₹{c.credit}</td>
                    <td className="right num">{rupees(num(c.maxLoss))}</td>
                    <td className="right num">{c.score}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </details>
    </li>
  )
}

export function Decisions({ snapshot }: { snapshot: AgentSnapshot }) {
  const decisions = snapshot.decisions ?? []
  return (
    <Card title="Every day’s decision">
      <p className="muted small">Newest first. Open a day to see the score of each part, what was set aside, and the best candidates.</p>
      {decisions.length ? (
        <ul className="rows decisions">
          {decisions.map((d) => (
            <DecisionItem key={d.day} decision={d} />
          ))}
        </ul>
      ) : (
        <p className="muted">No decisions yet.</p>
      )}
    </Card>
  )
}

export function Learning({ snapshot }: { snapshot: AgentSnapshot }) {
  const closed = snapshot.closed ?? []
  const lessons = partLessons(closed, snapshot.decisions ?? [])
  return (
    <>
      <p className="page-note">{AGENT_LEARNING_NOTE}</p>
      {closed.length < MIN_TRADES_TO_JUDGE && (
        <p className="note small">
          {closed.length} closed trades so far. Fewer than {MIN_TRADES_TO_JUDGE} is too few to judge any pattern; read these as early notes.
        </p>
      )}
      <Card title="Does higher conviction win more?">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Conviction</th>
                <th className="right">Trades</th>
                <th className="right">Won</th>
                <th className="right">Net</th>
              </tr>
            </thead>
            <tbody>
              {bands(closed).map((b) => (
                <tr key={b.label}>
                  <td>{b.label}</td>
                  <td className="right num">{b.trades}</td>
                  <td className="right num">{b.trades ? `${Math.round((b.wins / b.trades) * 100)}%` : '–'}</td>
                  <td className="right num">{signedRupees(b.net)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
      <Card title="How trades ended">
        {closed.length ? (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Exit</th>
                  <th className="right">Trades</th>
                  <th className="right">Net</th>
                </tr>
              </thead>
              <tbody>
                {exits(closed).map((e) => (
                  <tr key={e.reason}>
                    <td>{exitName(e.reason)}</td>
                    <td className="right num">{e.trades}</td>
                    <td className="right num">{signedRupees(e.net)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="muted">No closed trades yet.</p>
        )}
      </Card>
      <Card title="Which parts of the score went with wins?">
        <p className="muted small">Average share of full marks each part had when the trade was opened. A part that scores the same for wins and losses is not helping.</p>
        {lessons.length ? (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Part</th>
                  <th className="right">In wins</th>
                  <th className="right">In losses</th>
                </tr>
              </thead>
              <tbody>
                {lessons.map((l) => (
                  <tr key={l.name}>
                    <td>{l.name}</td>
                    <td className="right num">{share(l.wins)}</td>
                    <td className="right num">{share(l.losses)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="muted">Shown once trades it chose have closed.</p>
        )}
      </Card>
    </>
  )
}

export function DataHealth({ snapshot }: { snapshot: AgentSnapshot }) {
  const d = snapshot.data
  return (
    <Card title="Data" aside={d?.error ? <Pill kind="bad">Last fetch failed</Pill> : <Pill kind="good">Up to date</Pill>}>
      <dl className="facts">
        <dt>Source</dt>
        <dd>{d?.source ?? '–'}</dd>
        <dt>Trading days stored</dt>
        <dd>{d?.daysStored ?? 0}</dd>
        <dt>Latest day</dt>
        <dd>{d?.lastDay ? shortDay(d.lastDay) : 'None yet'}</dd>
        <dt>Fetched</dt>
        <dd>{d?.fetchedAt ? dateTime(d.fetchedAt) : '–'}</dd>
        <dt>Holidays (no file)</dt>
        <dd>{d?.holidays.length ? d.holidays.map(shortDay).join(', ') : 'None'}</dd>
        <dt>Last run</dt>
        <dd>{snapshot.ranAt ? dateTime(snapshot.ranAt) : '–'}</dd>
        <dt>Runs</dt>
        <dd>{AGENT_RUNS_IST}</dd>
      </dl>
      {d?.error && (
        <p className="error" role="alert">
          {d.error}. No new trades are opened from missing data; the agent tries again at the next run.
        </p>
      )}
      {snapshot.note && <p className="muted small">{snapshot.note}</p>}
    </Card>
  )
}

interface Line {
  who: 'you' | 'agent'
  text: string
}

export function Ask({ snapshot }: { snapshot: AgentSnapshot }) {
  const [lines, setLines] = useState<Line[]>([])
  const [draft, setDraft] = useState('')
  function ask(question: string) {
    const q = question.trim()
    if (!q) return
    setLines((old) => [...old, { who: 'you', text: q }, { who: 'agent', text: answer(q, snapshot) }])
    setDraft('')
  }
  return (
    <Card title="Ask the agent">
      <p className="muted small">Answers come straight from the agent’s journal, not from a language model, so they are always its real numbers.</p>
      <div className="actions">
        {AGENT_QUESTIONS.map((q) => (
          <button key={q} type="button" className="chip" onClick={() => ask(q)}>
            {q}
          </button>
        ))}
      </div>
      <ol className="chat" aria-live="polite">
        {lines.map((l, i) => (
          <li key={i} className={`chat-${l.who}`}>
            {l.text}
          </li>
        ))}
      </ol>
      <form
        className="chat-form"
        onSubmit={(e) => {
          e.preventDefault()
          ask(draft)
        }}
      >
        <input aria-label="Your question" placeholder="Ask about trades, P&L, the market…" value={draft} onChange={(e) => setDraft(e.target.value)} />
        <button type="submit" className="button">
          Ask
        </button>
      </form>
    </Card>
  )
}
