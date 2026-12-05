import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api } from '../api'
import type { Screen } from '../api/types'
import { Basket } from '../components/drawdown/Basket'
import { HowItWorks } from '../components/drawdown/HowItWorks'
import { Recommendations } from '../components/drawdown/Recommendations'
import { TodayCall } from '../components/drawdown/TodayCall'
import { TrackRecord } from '../components/drawdown/TrackRecord'
import { PastSignals } from '../components/screener/PastSignals'
import { RecoveryOdds } from '../components/screener/RecoveryOdds'
import { PRICES_NOT_LIVE, TABS, type TabId } from '../constants'
import { State } from '../components/ui'
import { messageOf } from '../lib/errors'
import { ago, dateTime } from '../lib/format'
import { nextScan } from '../lib/schedule'
import { useAsync } from '../lib/useAsync'
import { rank } from '../lib/verdict'

const isTab = (value: string | null): value is TabId => TABS.some((t) => t.id === value)

function Tabs({ screen, tab, onTab }: { screen: Screen; tab: TabId; onTab: (t: TabId) => void }) {
  const buys = rank(screen).filter((i) => i.verdict === 'buy').length
  return (
    <div className="page-tabs" role="tablist" aria-label="Sections">
      {TABS.map((t) => (
        <button key={t.id} type="button" role="tab" aria-selected={tab === t.id} className={tab === t.id ? 'page-tab on' : 'page-tab'} onClick={() => onTab(t.id)}>
          {t.label}
          {t.id === 'recommendations' ? ` (${screen.rows.length})` : t.id === 'basket' && buys ? ` (${Math.min(buys, 10)})` : ''}
        </button>
      ))}
    </div>
  )
}

export function DrawdownReversion() {
  const { data, error, loading, reload } = useAsync(() => api.getScreen(), [])
  // Index lists are extra: if they fail to load, the list simply has no Index filter.
  const indexLists = useAsync(() => api.getIndices(), [])
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState<string>()
  const [params, setParams] = useSearchParams()
  const wanted = params.get('tab')
  const tab: TabId = isTab(wanted) ? wanted : 'recommendations'
  const screen = data?.screen
  async function scanNow() {
    setBusy(true)
    setFailure(undefined)
    try {
      await api.startScreen()
      reload()
    } catch (e) {
      setFailure(messageOf(e))
    } finally {
      setBusy(false)
    }
  }
  const running = busy || Boolean(data?.running)
  return (
    <>
      <header className="page-head">
        <div>
          <h1>Drawdown Reversion</h1>
          <p className="muted">Buys steady companies after a deep fall, when the whole market has fallen too.</p>
        </div>
        <div className="scan-box">
          <p className="muted small" aria-label="Last scanned">
            {screen ? <>Last scanned <b>{dateTime(screen.createdAt)}</b> ({ago(screen.createdAt)}) · {screen.priced} of {screen.universe} stocks · </> : null}
            next scan <b>{dateTime(nextScan().toISOString())}</b> (weekdays at 6:30 pm IST)
          </p>
          <button type="button" className="button primary" disabled={running} onClick={scanNow}>
            {running ? 'Scanning…' : 'Scan now'}
          </button>
        </div>
      </header>
      {(failure ?? data?.error) && <p className="error" role="alert">{failure ?? data?.error}</p>}
      <State loading={loading} error={error} empty={!screen && 'No scan yet. Press Scan now; it takes under a minute.'}>
        {screen && (
          <>
            <TodayCall screen={screen} />
            <TrackRecord signals={screen.signals} />
            <Tabs screen={screen} tab={tab} onTab={(t) => setParams(t === 'recommendations' ? {} : { tab: t })} />
            {tab === 'recommendations' && <Recommendations screen={screen} indices={indexLists.data ?? []} />}
            {tab === 'basket' && <Basket screen={screen} />}
            {tab === 'chances' && <RecoveryOdds screen={screen} />}
            {tab === 'signals' && <PastSignals screen={screen} />}
            {tab === 'how' && <HowItWorks />}
            <p className="muted small">{PRICES_NOT_LIVE}</p>
          </>
        )}
      </State>
    </>
  )
}
