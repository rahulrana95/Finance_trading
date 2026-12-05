import { useMemo, useState } from 'react'
import type { Screen } from '../../api/types'
import { FIRST_ROWS, LEVELS, SCORE_NOTE, VERDICT_LABEL, type Verdict } from '../../constants'
import { price, rupees } from '../../lib/format'
import { demergerNote } from '../../lib/screen'
import { filterRanked, rank, reasonsOf, sortRanked, type Filters, type Ranked, type SortKey } from '../../lib/verdict'
import { StockPanel } from './StockPanel'

const VERDICTS: Verdict[] = ['buy', 'watch', 'avoid']
const SORTS: Record<SortKey, string> = { best: 'Best first (verdict, then score)', score: 'Score', below: 'Deepest fall', name: 'Name' }

function Row({ screen, item, open, onToggle }: { screen: Screen; item: Ranked; open: boolean; onToggle: () => void }) {
  const { row, verdict, score } = item
  const note = demergerNote(row)
  return (
    <li className={open ? 'rec open' : 'rec'}>
      <button type="button" className="rec-row" aria-expanded={open} aria-label={`${row.name}, ${VERDICT_LABEL[verdict]}, score ${score.pct}`} onClick={onToggle}>
        <span><b>{row.name}</b><span className="muted small block">{row.industry}</span></span>
        <span><span className="down">▼ {row.belowPct.toFixed(1)}%</span><span className="muted small block">high {rupees(row.yearHigh)}</span></span>
        <span className="num">{price(row.lastPrice)}</span>
        <span className="score-cell"><span className="score-n">{score.pct}</span><span className="bar"><i style={{ width: `${score.pct}%` }} /></span></span>
        <span><span className={`verdict v-${verdict}`}>{VERDICT_LABEL[verdict]}</span></span>
        <span className="small">{reasonsOf(screen, row).join(' · ')}{note && <span className="loss block">{note}</span>}</span>
        <span className="chev" aria-hidden="true">{open ? '⌄' : '›'}</span>
      </button>
      {open && <StockPanel screen={screen} row={row} verdict={verdict} score={score} />}
    </li>
  )
}

const START: Filters = { verdict: 'all', minLevel: 20, steadyOnly: false, industry: '', search: '' }

/** Every fallen stock with a verdict, a score and the reasons; press a row to open it. */
export function Recommendations({ screen }: { screen: Screen }) {
  const [filters, setFilters] = useState<Filters>(START)
  const [sortKey, setSortKey] = useState<SortKey>('best')
  const [openSymbol, setOpenSymbol] = useState<string>()
  const [showAll, setShowAll] = useState(false)
  const ranked = useMemo(() => rank(screen), [screen])
  const shown = useMemo(() => sortRanked(filterRanked(ranked, filters), sortKey), [ranked, filters, sortKey])
  const industries = useMemo(() => [...new Set(screen.rows.map((r) => r.industry))].sort(), [screen.rows])
  const set = (patch: Partial<Filters>) => setFilters((f) => ({ ...f, ...patch }))
  const count = (v: Verdict) => ranked.filter((r) => r.verdict === v).length
  const page = showAll ? shown : shown.slice(0, FIRST_ROWS)
  return (
    <section className="card">
      <div className="filters">
        <label>Verdict
          <select value={filters.verdict} onChange={(e) => set({ verdict: e.target.value as Filters['verdict'] })}>
            <option value="all">All</option>
            {VERDICTS.map((v) => <option key={v} value={v}>{VERDICT_LABEL[v]}</option>)}
          </select>
        </label>
        <label>Fell at least
          <select value={filters.minLevel} onChange={(e) => set({ minLevel: Number(e.target.value) })}>
            {LEVELS.map((l) => <option key={l} value={l}>{l}%</option>)}
          </select>
        </label>
        <label>Business
          <select value={filters.steadyOnly ? 'steady' : 'all'} onChange={(e) => set({ steadyOnly: e.target.value === 'steady' })}>
            <option value="all">All businesses</option><option value="steady">Steady, growing only</option>
          </select>
        </label>
        <label>Industry
          <select value={filters.industry} onChange={(e) => set({ industry: e.target.value })}>
            <option value="">All industries</option>
            {industries.map((i) => <option key={i} value={i}>{i}</option>)}
          </select>
        </label>
        <label>Find
          <input type="search" value={filters.search} placeholder="Name or symbol" onChange={(e) => set({ search: e.target.value })} />
        </label>
        <label>Sort by
          <select value={sortKey} onChange={(e) => setSortKey(e.target.value as SortKey)}>
            {(Object.keys(SORTS) as SortKey[]).map((k) => <option key={k} value={k}>{SORTS[k]}</option>)}
          </select>
        </label>
      </div>
      <p className="counts small">
        {VERDICTS.map((v) => (
          <button key={v} type="button" className={`count-chip v-${v}${filters.verdict === v ? ' on' : ''}`} onClick={() => set({ verdict: filters.verdict === v ? 'all' : v })}>
            {VERDICT_LABEL[v]} {count(v)}
          </button>
        ))}
        <span className="muted">Showing {page.length} of {shown.length}. Press a row to open its chart, plan and history.</span>
      </p>
      {shown.length === 0 ? (
        <p className="muted">No stock matches.</p>
      ) : (
        <>
          <div className="rec-head small muted" aria-hidden="true">
            <span>Stock</span><span>Down from high</span><span>Price</span><span>Score (out of 100)</span><span>Verdict</span><span>Why</span><span />
          </div>
          <ul className="rec-list" aria-label="Recommendations">
            {page.map((item) => (
              <Row key={item.row.symbol} screen={screen} item={item} open={openSymbol === item.row.symbol} onToggle={() => setOpenSymbol(openSymbol === item.row.symbol ? undefined : item.row.symbol)} />
            ))}
          </ul>
          {shown.length > FIRST_ROWS && (
            <button type="button" className="button" onClick={() => setShowAll(!showAll)}>{showAll ? `Show the first ${FIRST_ROWS}` : `Show all ${shown.length}`}</button>
          )}
        </>
      )}
      <p className="muted small">{SCORE_NOTE}</p>
    </section>
  )
}
