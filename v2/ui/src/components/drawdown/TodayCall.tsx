import type { Screen } from '../../api/types'
import { CALL_TEXT, CALL_TITLE, MARKET_KIND } from '../../constants'
import { whole } from '../../lib/format'
import { basketOf, meterOf, rank } from '../../lib/verdict'
import { Pill } from '../ui'

/** The one-line answer for today, and where Nifty sits against the watch and buy lines. */
export function TodayCall({ screen }: { screen: Screen }) {
  const items = rank(screen)
  const buys = items.filter((i) => i.verdict === 'buy').length
  const watch = items.filter((i) => i.verdict === 'watch').length
  const meter = meterOf(screen)
  const headline = buys
    ? `${buys} ${buys === 1 ? 'stock qualifies' : 'stocks qualify'}. Suggested basket: ${basketOf(items).length}.`
    : `No buy today. ${watch} steady ${watch === 1 ? 'business' : 'businesses'} on the watch list.`
  return (
    <section className="card call" aria-label="Today's call">
      <div>
        <Pill kind={MARKET_KIND[screen.market]}>{CALL_TITLE[screen.market]}</Pill>
        <h2 className="call-title">{headline}</h2>
        <p className="muted">Nifty is {screen.marketBelowPct.toFixed(1)}% below its 1-year high. {CALL_TEXT[screen.market]}</p>
      </div>
      {meter && (
        <div>
          <p className="muted small">Nifty {whole(meter.close)} · 1-year high {whole(meter.high)}</p>
          <div className="meter-bar" role="meter" aria-label="Nifty fall from its 1-year high" aria-valuemin={0} aria-valuemax={20} aria-valuenow={screen.marketBelowPct}>
            <span className="zone-watch" /><span className="zone-buy" />
            <i style={{ left: `${meter.share * 100}%` }} />
          </div>
          <div className="meter-labels small muted">
            <span>At its high</span><span>−10% watch ({whole(meter.watchAt)})</span><span>−15% buy ({whole(meter.buyAt)})</span>
          </div>
        </div>
      )}
    </section>
  )
}
