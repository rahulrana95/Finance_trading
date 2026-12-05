import { useMemo, useState } from 'react'
import type { IndexList, Screen, Size } from '../../api/types'
import { FALL_CEILING, FALL_FLOOR, FNO_NAME, FALL_PRESETS, FIRST_ROWS, SCORE_NOTE, SIZE_LABEL, VERDICT_LABEL, type Verdict } from '../../constants'
import { crores, price, rupees, shares } from '../../lib/format'
import { demergerNote } from '../../lib/screen'
import { filterRanked, firstDir, rank, reasonsOf, sortByRules, type Filters, type Ranked, type SortKey, type SortRule } from '../../lib/verdict'
import { StockPanel } from './StockPanel'
import { Logo } from '../Logo'

const VERDICTS: Verdict[] = ['buy', 'watch', 'avoid']
const SIZES: Exclude<Size, ''>[] = ['large', 'mid', 'small']
const SORTS: Record<SortKey, string> = {
  best: 'Verdict', score: 'Score', size: 'Size (large, mid, small)', cap: 'Market cap', traded: 'Traded a day', below: 'Down from high', price: 'Price', name: 'Name',
}
const DIR_WORD: Record<SortKey, [string, string]> = {
  best: ['Avoid first', 'Buy first'], score: ['low first', 'high first'], size: ['small first', 'large first'], cap: ['small first', 'large first'],
  traded: ['least first', 'most first'], below: ['least first', 'most first'], price: ['low first', 'high first'], name: ['A to Z', 'Z to A'],
}
const MAX_RULES = 4
const word = (r: SortRule) => DIR_WORD[r.key][r.dir === 'asc' ? 0 : 1]
const COLUMNS: [SortKey | null, string][] = [
  ['name', 'Stock'], ['below', 'Down from high'], ['price', 'Price'], ['cap', 'Market cap'], ['traded', 'Traded a day'],
  ['score', 'Score (of 100)'], ['best', 'Verdict'], [null, 'Why'],
]
const ARROW = { asc: '▲', desc: '▼' } as const

/** "F&O · lot 400", "F&O" or "No F&O"; empty when the F&O list is not loaded. */
export function fnoLabel(indices: IndexList[], symbol: string): string {
  const list = indices.find((i) => i.name === FNO_NAME)
  if (!list) return ''
  const found = list.members.find((m) => m.symbol === symbol)
  if (!found) return 'No F&O'
  return found.lot ? `F&O · lot ${found.lot.toLocaleString('en-IN')}` : 'F&O'
}
const START_SORT: SortRule[] = [{ key: 'best', dir: 'desc' }, { key: 'score', dir: 'desc' }, { key: 'below', dir: 'desc' }]

function Row({ screen, item, open, onToggle, indexNames, fno }: { screen: Screen; item: Ranked; open: boolean; onToggle: () => void; indexNames: string[]; fno: string }) {
  const { row, verdict, score } = item
  const note = demergerNote(row)
  return (
    <li className={open ? 'rec open' : 'rec'}>
      <button type="button" className="rec-row" aria-expanded={open} aria-label={`${row.name}, ${VERDICT_LABEL[verdict]}, score ${score.pct}`} onClick={onToggle}>
        <span className="rec-name"><Logo symbol={row.symbol} name={row.name} /><span><b>{row.name}</b><span className="muted small block">{row.industry}{fno && <> · <span className={fno === 'No F&O' ? 'fno fno-no' : 'fno'}>{fno}</span></>}</span></span></span>
        <span><span className="down">▼ {row.belowPct.toFixed(1)}%</span><span className="muted small block">high {rupees(row.yearHigh)}</span></span>
        <span className="num">{price(row.lastPrice)}</span>
        <span className="num">{crores(row.marketCap)}{row.size && <span className="muted small block">{SIZE_LABEL[row.size]} cap</span>}</span>
        <span className="num">{crores(row.tradedValue)}<span className="muted small block">{shares(row.volume)} shares</span></span>
        <span className="score-cell"><span className="score-n">{score.pct}</span><span className="bar"><i style={{ width: `${score.pct}%` }} /></span></span>
        <span><span className={`verdict v-${verdict}`}>{VERDICT_LABEL[verdict]}</span></span>
        <span className="small">{reasonsOf(screen, row).join(' · ')}{note && <span className="loss block">{note}</span>}</span>
        <span className="chev" aria-hidden="true">{open ? '⌄' : '›'}</span>
      </button>
      {open && <StockPanel screen={screen} row={row} verdict={verdict} score={score} indexNames={indexNames} />}
    </li>
  )
}

const START: Filters = { index: '', verdict: 'all', minFall: FALL_FLOOR, maxFall: FALL_CEILING, steadyOnly: false, industry: '', size: '', search: '' }

/** Every fallen stock with a verdict, a score and the reasons; press a row to open it. */
export function Recommendations({ screen, indices = [] }: { screen: Screen; indices?: IndexList[] }) {
  const [filters, setFilters] = useState<Filters>(START)
  const [rules, setRules] = useState<SortRule[]>(START_SORT)
  const [openSymbol, setOpenSymbol] = useState<string>()
  const [showAll, setShowAll] = useState(false)
  const ranked = useMemo(() => rank(screen), [screen])
  const members = useMemo(() => new Set(indices.find((i) => i.name === filters.index)?.members.map((m) => m.symbol)), [indices, filters.index])
  const inIndex = useMemo(() => {
    const by = new Map<string, string[]>()
    for (const i of indices) for (const m of i.members) by.set(m.symbol, [...(by.get(m.symbol) ?? []), i.name])
    return by
  }, [indices])
  const shown = useMemo(() => sortByRules(filterRanked(ranked, filters, members), rules), [ranked, filters, members, rules])
  const industries = useMemo(() => [...new Set(screen.rows.map((r) => r.industry))].sort(), [screen.rows])
  const set = (patch: Partial<Filters>) => setFilters((f) => ({ ...f, ...patch }))
  const flip = (r: SortRule): SortRule => ({ key: r.key, dir: r.dir === 'asc' ? 'desc' : 'asc' })
  /** A heading press sorts by that column alone; pressing the only sort column again reverses it. */
  const sortBy = (key: SortKey) => setRules((rs) => (rs.length === 1 && rs[0]?.key === key ? [flip(rs[0])] : [{ key, dir: firstDir(key) }]))
  const flipAt = (i: number) => setRules((rs) => rs.map((r, j) => (j === i ? flip(r) : r)))
  const removeAt = (i: number) => setRules((rs) => rs.filter((_, j) => j !== i))
  const add = (key: SortKey) => setRules((rs) => [...rs, { key, dir: firstDir(key) }])
  const unused = (Object.keys(SORTS) as SortKey[]).filter((k) => !rules.some((r) => r.key === k))
  const place = (key: SortKey) => rules.findIndex((r) => r.key === key)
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
        <fieldset className="fall-range">
          <legend>Fell from 1-year high: <b>{filters.minFall}% to {filters.maxFall}%</b></legend>
          <div className="fall-sliders">
            <input type="range" aria-label="Fell at least (%)" min={FALL_FLOOR} max={FALL_CEILING} step={1} value={filters.minFall} onChange={(e) => set({ minFall: Math.min(Number(e.target.value), filters.maxFall) })} />
            <input type="range" aria-label="Fell at most (%)" min={FALL_FLOOR} max={FALL_CEILING} step={1} value={filters.maxFall} onChange={(e) => set({ maxFall: Math.max(Number(e.target.value), filters.minFall) })} />
          </div>
          <div className="fall-presets">
            {FALL_PRESETS.map(([lo, hi]) => (
              <button key={`${lo}-${hi}`} type="button" className={filters.minFall === lo && filters.maxFall === hi ? 'preset on' : 'preset'} onClick={() => set({ minFall: lo, maxFall: hi })}>
                {hi === FALL_CEILING ? `${lo}%+` : `${lo}–${hi}%`}
              </button>
            ))}
          </div>
        </fieldset>
        <label>Business
          <select value={filters.steadyOnly ? 'steady' : 'all'} onChange={(e) => set({ steadyOnly: e.target.value === 'steady' })}>
            <option value="all">All businesses</option><option value="steady">Steady, growing only</option>
          </select>
        </label>
        <label>Size
          <select value={filters.size} onChange={(e) => set({ size: e.target.value as Size })}>
            <option value="">All sizes</option>
            {SIZES.map((z) => <option key={z} value={z}>{SIZE_LABEL[z]} cap</option>)}
          </select>
        </label>
        {indices.length > 0 && (
          <label>Index
            <select value={filters.index} onChange={(e) => set({ index: e.target.value })}>
              <option value="">All indices</option>
              {[...new Set(indices.map((i) => i.group))].map((g) => (
                <optgroup key={g} label={g}>
                  {indices.filter((i) => i.group === g).map((i) => <option key={i.name} value={i.name}>{i.name} ({i.members.length})</option>)}
                </optgroup>
              ))}
            </select>
          </label>
        )}
        <label>Industry
          <select value={filters.industry} onChange={(e) => set({ industry: e.target.value })}>
            <option value="">All industries</option>
            {industries.map((i) => <option key={i} value={i}>{i}</option>)}
          </select>
        </label>
        <label>Find
          <input type="search" value={filters.search} placeholder="Name or symbol" onChange={(e) => set({ search: e.target.value })} />
        </label>
      </div>
      <div className="sort-bar" role="group" aria-label="Sort order">
        <span className="small muted">Sort by</span>
        {rules.map((r, i) => (
          <span key={r.key} className="sort-chip">
            {i > 0 && <span className="muted small">then</span>}
            <button type="button" className="sort-chip-main" aria-label={`${SORTS[r.key]}, ${word(r)}. Press to reverse`} onClick={() => flipAt(i)}>
              <b>{SORTS[r.key]}</b> {word(r)} <span aria-hidden="true">{ARROW[r.dir]}</span>
            </button>
            {rules.length > 1 && (
              <button type="button" className="sort-chip-x" aria-label={`Stop sorting by ${SORTS[r.key]}`} onClick={() => removeAt(i)}>×</button>
            )}
          </span>
        ))}
        {rules.length < MAX_RULES && (
          <select aria-label="Then sort by" value="" onChange={(e) => add(e.target.value as SortKey)}>
            <option value="">+ then by…</option>
            {unused.map((k) => <option key={k} value={k}>{SORTS[k]}</option>)}
          </select>
        )}
        <button type="button" className="sort-reset small" onClick={() => setRules(START_SORT)}>Reset</button>
      </div>
      <p className="counts small">
        {VERDICTS.map((v) => (
          <button key={v} type="button" className={`count-chip v-${v}${filters.verdict === v ? ' on' : ''}`} onClick={() => set({ verdict: filters.verdict === v ? 'all' : v })}>
            {VERDICT_LABEL[v]} {count(v)}
          </button>
        ))}
        <span className="muted">Showing {page.length} of {shown.length}. Press a heading to sort by it alone, or build an order above; press a row to open it.</span>
      </p>
      {shown.length === 0 ? (
        <p className="muted">No stock matches.</p>
      ) : (
        <>
          <div className="rec-head small muted">
            {COLUMNS.map(([key, label]) =>
              key ? (
                <button key={label} type="button" className={place(key) >= 0 ? 'sort-button on' : 'sort-button'} aria-label={`Sort by ${label}`} onClick={() => sortBy(key)}>
                  {label}
                  <span className="sort-mark" aria-hidden="true">
                    {place(key) >= 0 ? `${ARROW[(rules[place(key)] as SortRule).dir]}${rules.length > 1 ? place(key) + 1 : ''}` : '↕'}
                  </span>
                </button>
              ) : (
                <span key={label}>{label}</span>
              ),
            )}
            <span />
          </div>
          <ul className="rec-list" aria-label="Recommendations">
            {page.map((item) => (
              <Row key={item.row.symbol} screen={screen} item={item} indexNames={inIndex.get(item.row.symbol) ?? []} fno={fnoLabel(indices, item.row.symbol)} open={openSymbol === item.row.symbol} onToggle={() => setOpenSymbol(openSymbol === item.row.symbol ? undefined : item.row.symbol)} />
            ))}
          </ul>
          {shown.length > FIRST_ROWS && (
            <button type="button" className="button" onClick={() => setShowAll(!showAll)}>{showAll ? `Show the first ${FIRST_ROWS}` : `Show all ${shown.length}`}</button>
          )}
        </>
      )}
      <p className="muted small">{SCORE_NOTE} Market cap is shares outstanding × last price; traded a day is the average over the last month.</p>
    </section>
  )
}
