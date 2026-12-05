import type { Signal } from '../../api/types'
import { TRACK_NOTE } from '../../constants'
import { signed } from '../../lib/format'
import { trackRecordOf } from '../../lib/verdict'

/** How every past Buy signal turned out, with the risk next to the return. */
export function TrackRecord({ signals }: { signals: Signal[] }) {
  const t = trackRecordOf(signals)
  if (!t) return null
  const tiles = [
    [`${t.buys}`, `buys in ${t.falls} market falls`],
    [`${t.rose20Pct}%`, `rose 20% within a year (of ${t.known} with a full year)`],
    [signed(t.medianYearPct), 'typical result a year later'],
    [`${t.fellFurtherPct}%`, 'fell another 20% first'],
    [signed(t.worstYearPct), 'worst single buy a year later'],
  ]
  return (
    <section className="card" aria-label="Track record">
      <p className="muted small">{TRACK_NOTE}</p>
      <div className="record">
        {tiles.map(([value, label]) => (
          <div key={label}><b>{value}</b><span className="muted small">{label}</span></div>
        ))}
      </div>
    </section>
  )
}
