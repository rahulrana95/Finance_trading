import { useSearchParams } from 'react-router-dom'
import { api } from '../api'
import type { AgentSnapshot } from '../api/types'
import { Overview } from '../components/agent/Overview'
import { Ask, DataHealth, Decisions, Learning } from '../components/agent/Tabs'
import { State } from '../components/ui'
import { AGENT_RUNS_IST, AGENT_TABS, type AgentTabId } from '../constants'
import { ago, shortDay } from '../lib/format'
import { useAsync } from '../lib/useAsync'

const isTab = (value: string | null): value is AgentTabId => AGENT_TABS.some((t) => t.id === value)

function Waiting({ snapshot }: { snapshot: AgentSnapshot }) {
  const start = snapshot.startDay ? ` Its first trading day is ${shortDay(snapshot.startDay)}.` : ''
  return (
    <p className="page-note">
      The agent has no trading day yet.{start} It reads NSE’s F&amp;O file at {AGENT_RUNS_IST} and decides at each day’s closing prices.
    </p>
  )
}

export function OptionsAgent() {
  const { data, error, loading, reload } = useAsync(() => api.getAgent(), [])
  const [params, setParams] = useSearchParams()
  const wanted = params.get('tab')
  const tab: AgentTabId = isTab(wanted) ? wanted : 'overview'
  const running = data?.status === 'running'
  return (
    <>
      <div className="page-head">
        <div>
          <h1>Options agent</h1>
          <p className="muted">Paper trading only. Sells hedged Nifty option spreads (short delta 0.12 or less, next week’s expiry) when its conviction score is 50 or more.</p>
        </div>
        {data?.asOf && (
          <span className="muted small">
            Prices as of {shortDay(data.asOf)}
            {data.ranAt && ` · checked ${ago(data.ranAt)}`}
          </span>
        )}
      </div>
      <State loading={loading} error={error}>
        {data && !running && <Waiting snapshot={data} />}
        {data && (
          <>
            <div className="page-tabs" role="tablist" aria-label="Sections">
              {AGENT_TABS.map((t) => (
                <button key={t.id} type="button" role="tab" aria-selected={tab === t.id} className={tab === t.id ? 'page-tab on' : 'page-tab'} onClick={() => setParams({ tab: t.id })}>
                  {t.label}
                </button>
              ))}
            </div>
            {tab === 'overview' && running && <Overview snapshot={data} onChange={reload} />}
            {tab === 'decisions' && <Decisions snapshot={data} />}
            {tab === 'learning' && <Learning snapshot={data} />}
            {tab === 'data' && <DataHealth snapshot={data} />}
            {tab === 'ask' && <Ask snapshot={data} />}
          </>
        )}
      </State>
    </>
  )
}
