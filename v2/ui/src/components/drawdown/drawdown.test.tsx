import { fireEvent, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { api, resetMockApi } from '../../api'
import { MOCK_DAILY_NIFTY, MOCK_DAILY_STOCK, MOCK_INDICES, MOCK_SCREEN, recovery } from '../../api/mock/data'
import type { DayClose, ScreenRow } from '../../api/types'
import { addDays } from '../../lib/signals'
import { NiftyMove } from './NiftyMove'
import { PlanBox } from './PlanBox'
import { Recommendations, fnoLabel } from './Recommendations'
import { RecoveryTable } from './RecoveryTable'
import { StockChart } from './StockChart'
import { StockPanel } from './StockPanel'
import { TrackRecord } from './TrackRecord'
import { WhyBox } from './WhyBox'
import { BounceBox, bounceLevel } from './BounceBox'
import { levelsOf, turnOf } from '../../lib/levels'
import { rowOdds } from '../../lib/screen'

afterEach(() => {
  vi.restoreAllMocks()
  resetMockApi()
})

const kpit = MOCK_SCREEN.rows[1] as ScreenRow
const wave = (scale: number, shift = 0): DayClose[] =>
  Array.from({ length: 300 }, (_, i) => ({ day: addDays('2022-01-03', i), close: 1000 + scale * 100 * Math.sin(i / 7) + shift * i }))

describe('StockChart', () => {
  it('draws the stock and Nifty with recovery bands and labels', () => {
    const { container } = render(<StockChart name="KPIT" stock={MOCK_DAILY_STOCK} nifty={MOCK_DAILY_NIFTY} />)
    expect(screen.getByRole('img', { name: 'KPIT against Nifty since 2019, recovery periods shaded' })).toBeInTheDocument()
    expect(container.querySelectorAll('.band-back').length).toBeGreaterThan(0)
    expect(container.querySelectorAll('.band-open')).toHaveLength(1)
    expect(screen.getByText(/· not back$/)).toBeInTheDocument()
    expect(screen.getByText(/Nifty: ₹100 in 2019 is ₹\d+ now/)).toBeInTheDocument()
  })
  it('draws support and resistance lines when given levels, and says so in the legend', () => {
    const { container } = render(<StockChart name="KPIT" stock={MOCK_DAILY_STOCK} nifty={MOCK_DAILY_NIFTY} levels={levelsOf(MOCK_DAILY_STOCK)} />)
    expect(container.querySelectorAll('.level-support').length).toBeGreaterThan(0)
    expect(container.querySelectorAll('.level-resist').length).toBeGreaterThan(0)
    expect(screen.getByText(/resistance, last 2 years/)).toBeInTheDocument()
    const none = { supports: [], resistances: [], low: { day: '2025-01-01', close: 1 }, high: { day: '2025-01-02', close: 2 }, busiest: null }
    render(<StockChart name="Bare" stock={MOCK_DAILY_STOCK} nifty={[]} levels={none} />)
    expect(screen.getAllByText(/resistance, last 2 years/)).toHaveLength(1)
  })
  it('draws a flat stock with no Nifty line, and says when there is nothing to draw', () => {
    const flat = MOCK_DAILY_STOCK.map((c) => ({ ...c, close: 10 }))
    const { container } = render(<StockChart name="Flat" stock={flat} nifty={[]} />)
    expect(container.querySelector('.line-nifty')).toBeNull()
    expect(screen.queryByText(/Nifty: ₹100/)).toBeNull()
    render(<StockChart name="None" stock={[]} nifty={[]} />)
    expect(screen.getByText('No price history to draw.')).toBeInTheDocument()
  })
  it('shows the stock and Nifty on the day under the pointer, and hides them when it leaves', () => {
    render(<StockChart name="KPIT" stock={MOCK_DAILY_STOCK} nifty={MOCK_DAILY_NIFTY} />)
    const chart = screen.getByRole('img')
    fireEvent.mouseMove(chart, { clientX: 10 })
    expect(screen.queryByRole('status')).toBeNull() // no size yet: nothing to measure against
    chart.getBoundingClientRect = () => ({ left: 0, width: 1000 }) as DOMRect
    fireEvent.mouseMove(chart, { clientX: 14 })
    const tip = screen.getByRole('status')
    expect(tip).toHaveTextContent(/KPIT .* \(₹100 → ₹100\)/)
    expect(tip).toHaveTextContent(/Nifty 10,000/)
    expect(tip).not.toHaveAttribute('data-right')
    fireEvent.mouseMove(chart, { clientX: 990 })
    expect(screen.getByRole('status')).toHaveAttribute('data-right')
    fireEvent.mouseLeave(chart)
    expect(screen.queryByRole('status')).toBeNull()
  })
  it('shows only the stock on hover when there is no Nifty', () => {
    render(<StockChart name="Solo" stock={MOCK_DAILY_STOCK} nifty={[]} />)
    const chart = screen.getByRole('img')
    chart.getBoundingClientRect = () => ({ left: 0, width: 1000 }) as DOMRect
    fireEvent.mouseMove(chart, { clientX: 500 })
    expect(screen.getByRole('status')).not.toHaveTextContent('Nifty')
  })
})

describe('BounceBox', () => {
  const odds = rowOdds(MOCK_SCREEN, kpit)
  it('grades the bounce from measured odds', () => {
    expect([bounceLevel(undefined), bounceLevel(64), bounceLevel(65), bounceLevel(80)]).toEqual(['low', 'low', 'medium', 'high'])
  })
  it('shows the confidence, floors, ceilings, range, busiest band and turning signs', () => {
    render(<BounceBox row={kpit} odds={odds} levels={levelsOf(MOCK_DAILY_STOCK)} turn={turnOf(MOCK_DAILY_STOCK)} />)
    const box = screen.getByRole('region', { name: 'Bounce check for KPIT Technologies' })
    expect(box).toHaveTextContent(/confidence/)
    expect(box).toHaveTextContent(/of 100 similar falls rose 10% within 3 months/)
    expect(box).toHaveTextContent('Back to its 1-year high of ₹1,269.80 is +144% away.')
    expect(within(box).getByRole('heading', { name: 'Support below (floors)' })).toBeInTheDocument()
    expect(box).toHaveTextContent(/turned here once/)
    expect(box).toHaveTextContent(/Most traded between/)
    expect(box).toHaveTextContent(/above its 1-year low/)
    expect(box).toHaveTextContent(/× its normal volume/)
  })
  it('copes with no odds, no levels, flat levels and no volume', () => {
    const flat = { supports: [], resistances: [{ price: 120, touches: 3, lastDay: '2026-01-01', distancePct: 5 }], low: { day: '2025-01-01', close: 90 }, high: { day: '2025-06-01', close: 130 }, busiest: null }
    const { unmount } = render(<BounceBox row={kpit} odds={undefined} levels={flat} turn={{ low: { day: '2026-11-17', close: 500 }, abovePct: 0, daysSinceLow: 0, aboveShortAvg: false, volumeTimes: null }} />)
    const box = screen.getByRole('region')
    expect(box).toHaveTextContent('Low confidence')
    expect(box).toHaveTextContent('No similar past falls to measure a bounce from.')
    expect(box).toHaveTextContent('Below every turning point of the last 2 years.')
    expect(box).toHaveTextContent('turned here 3 times')
    expect(box).not.toHaveTextContent('Most traded')
    expect(box).toHaveTextContent('At its 1-year low today')
    expect(box).toHaveTextContent('Below its 20-day average')
    expect(box).toHaveTextContent('Volume not known')
    unmount()
    render(<BounceBox row={kpit} odds={odds} levels={{ ...flat, resistances: [] }} turn={null} />)
    expect(screen.getByRole('region')).toHaveTextContent('No turning point above in the last 2 years.')
    expect(screen.getByRole('region')).not.toHaveTextContent('Is it turning?')
    render(<BounceBox row={kpit} odds={odds} levels={null} turn={null} />)
    expect(screen.getAllByRole('region')[1]).not.toHaveTextContent('Support below')
  })
  it('rates high and medium when the odds say so', () => {
    const at = (pct: number) => ({ ...(odds as NonNullable<typeof odds>), chances: (odds as NonNullable<typeof odds>).chances.map((c) => (c.targetPct === 10 && c.months === 3 ? { ...c, pct } : c)) })
    const { unmount } = render(<BounceBox row={kpit} odds={at(85)} levels={null} turn={null} />)
    expect(screen.getByRole('region')).toHaveTextContent('High confidence')
    unmount()
    const only = { ...at(70), chances: at(70).chances.filter((c) => !(c.targetPct === 20 && c.months === 12)) }
    render(<BounceBox row={kpit} odds={only} levels={null} turn={{ low: { day: '2026-10-01', close: 400 }, abovePct: 30, daysSinceLow: 30, aboveShortAvg: true, volumeTimes: 0.6 }} />)
    expect(screen.getByRole('region')).toHaveTextContent('Medium confidence')
    expect(screen.getByRole('region')).toHaveTextContent(/rose 10% within 3 months\. Back/)
    expect(screen.getByRole('region')).toHaveTextContent('Above its 20-day average')
  })
})

describe('WhyBox', () => {
  const vedl = MOCK_SCREEN.rows[0] as ScreenRow
  it('sets the fall against Nifty, the industry, results and the biggest drops', () => {
    render(<WhyBox row={vedl} />)
    const box = screen.getByLabelText('Why Vedanta fell')
    expect(within(box).getByRole('heading')).toHaveTextContent('Why it fell:')
    expect(box).toHaveTextContent(/Nifty over the same days: −2%/)
    expect(box).toHaveTextContent(/Metals & Mining stocks \(6\) over the same days: median −18%, so it fell much more than its industry/)
    expect(box).toHaveTextContent(/revenue −14%, profit −48%/)
    expect(box).toHaveTextContent(/−12\.4% on .* \(6\.1× normal volume\); −6\.2% on [^(]*\./)
    expect(within(box).getByRole('link', { name: 'NSE announcements' })).toHaveAttribute('href', expect.stringContaining('symbol=VEDL'))
    expect(within(box).getByRole('link', { name: 'Results on Screener' })).toHaveAttribute('href', 'https://www.screener.in/company/VEDL/')
  })
  it('says when the industry fell as much, and when there is nothing to compare', () => {
    const { unmount } = render(<WhyBox row={kpit} />)
    expect(screen.getByLabelText(/Why/)).toHaveTextContent('most of the fall was industry-wide')
    unmount()
    const bare = { ...vedl, why: { ...vedl.why, sectorPct: null, niftyPct: null, quarter: '', drops: [] } }
    render(<WhyBox row={bare} />)
    const box = screen.getByLabelText(/Why/)
    expect(box).toHaveTextContent('No other stock from its industry in the list to compare with.')
    expect(box).toHaveTextContent('Nifty over the same days: not known.')
    expect(box).toHaveTextContent('No quarterly results available.')
    expect(box).not.toHaveTextContent('Biggest one-day drops')
  })
})

describe('Recommendations by NSE index', () => {
  it('filters by index, groups the choices, and shows a stock\'s indices when opened', async () => {
    const user = userEvent.setup()
    render(<Recommendations screen={MOCK_SCREEN} indices={MOCK_INDICES} />)
    const pick = screen.getByLabelText('Index')
    expect(within(pick).getByRole('group', { name: 'Sector' })).toBeInTheDocument()
    expect(within(pick).getByRole('option', { name: 'Nifty Midcap 150 (2)' })).toBeInTheDocument()
    await user.selectOptions(pick, 'Nifty Midcap 150')
    const list = screen.getByRole('list', { name: 'Recommendations' })
    expect(within(list).getAllByRole('button').map((b) => b.getAttribute('aria-label')?.split(',')[0])).toEqual(['KPIT Technologies', 'PI Industries'])
    await user.click(within(list).getByRole('button', { name: /^KPIT Technologies/ }))
    expect(screen.getByLabelText('NSE indices')).toHaveTextContent('Nifty Midcap 150Nifty ITF&O stocks')
  })
  it('says on each row whether the stock has F&O, with its lot size', () => {
    render(<Recommendations screen={MOCK_SCREEN} indices={MOCK_INDICES} />)
    const list = screen.getByRole('list', { name: 'Recommendations' })
    expect(within(list).getByRole('button', { name: /^KPIT Technologies/ })).toHaveTextContent('F&O · lot 400')
    expect(within(list).getByRole('button', { name: /^PI Industries/ }).querySelector('.fno')).toHaveTextContent(/^F&O$/)
    expect(within(list).getByRole('button', { name: /^Swiggy/ }).querySelector('.fno-no')).toHaveTextContent('No F&O')
    expect(within(screen.getByLabelText('Index')).getByRole('group', { name: 'Derivatives' })).toBeInTheDocument()
  })
  it('says nothing about F&O when the F&O list is not loaded', () => {
    expect(fnoLabel(MOCK_INDICES.slice(0, 2), 'VEDL')).toBe('')
    expect(fnoLabel(MOCK_INDICES, 'VEDL')).toBe('F&O · lot 1,150')
    expect(fnoLabel(MOCK_INDICES, 'PIIND')).toBe('F&O')
  })
  it('hides the Index filter without lists, and says when a stock is in none', async () => {
    const user = userEvent.setup()
    render(<Recommendations screen={MOCK_SCREEN} />)
    expect(screen.queryByLabelText('Index')).toBeNull()
    await user.click(screen.getByRole('button', { name: /^Swiggy/ }))
    expect(screen.getByLabelText('NSE indices')).toHaveTextContent('Not in any of the NSE indices tracked')
  })
})

describe('Recommendations fall range', () => {
  it('keeps stocks within the chosen fall, from sliders or presets, and never lets the ends cross', async () => {
    const user = userEvent.setup()
    render(<Recommendations screen={MOCK_SCREEN} />)
    const names = () => within(screen.getByRole('list', { name: 'Recommendations' })).getAllByRole('button').map((b) => b.getAttribute('aria-label')?.split(',')[0])
    const low = screen.getByLabelText('Fell at least (%)')
    const high = screen.getByLabelText('Fell at most (%)')
    fireEvent.change(low, { target: { value: '56' } })
    fireEvent.change(high, { target: { value: '60' } })
    expect(names()).toEqual(['KPIT Technologies', 'Swiggy'])
    expect(screen.getByRole('group', { name: /Fell from 1-year high/ })).toHaveTextContent('56% to 60%')
    fireEvent.change(low, { target: { value: '80' } })
    expect(low).toHaveValue('60')
    fireEvent.change(high, { target: { value: '30' } })
    expect(high).toHaveValue('60')
    await user.click(screen.getByRole('button', { name: '30–50%' }))
    expect(screen.getByRole('button', { name: '30–50%' })).toHaveClass('on')
    expect(screen.getByText('No stock matches.')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: '20%+' }))
    expect(names()).toHaveLength(5)
  })
})

describe('Recommendations sorting', () => {
  const names = () => within(screen.getByRole('list', { name: 'Recommendations' })).getAllByRole('button').map((b) => b.getAttribute('aria-label')?.split(',')[0])
  it('sorts by a heading alone, reverses on a second press, and filters by size', async () => {
    const user = userEvent.setup()
    render(<Recommendations screen={MOCK_SCREEN} />)
    expect(screen.getByRole('button', { name: 'Sort by Verdict' })).toHaveTextContent('▼1')
    await user.click(screen.getByRole('button', { name: 'Sort by Market cap' }))
    expect(names()).toEqual(['Vedanta', 'PI Industries', 'KPIT Technologies', 'Swiggy', 'Nestle India'])
    expect(screen.getByRole('button', { name: 'Sort by Market cap' })).toHaveTextContent(/▼$/)
    expect(screen.queryByRole('button', { name: /Stop sorting/ })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Sort by Market cap' }))
    expect(names()[0]).toBe('Nestle India')
    expect(screen.getByRole('button', { name: 'Sort by Market cap' })).toHaveTextContent('▲')
    await user.click(screen.getByRole('button', { name: 'Sort by Stock' }))
    expect(names()[0]).toBe('KPIT Technologies')
    await user.click(screen.getByRole('button', { name: 'Sort by Stock' }))
    expect(names()[0]).toBe('Vedanta')
    await user.selectOptions(screen.getByLabelText('Size'), 'small')
    expect(names()).toEqual(['Swiggy'])
    expect(screen.getByText('₹4,120 Cr')).toBeInTheDocument()
    expect(screen.getByText('0.3 L shares')).toBeInTheDocument()
  })
  it('sorts by several columns in priority: size first, then score, then reversed, removed and reset', async () => {
    const user = userEvent.setup()
    render(<Recommendations screen={MOCK_SCREEN} />)
    await user.click(screen.getByRole('button', { name: 'Sort by Score (of 100)' }))
    expect(names().slice(0, 4)).toEqual(['Vedanta', 'KPIT Technologies', 'PI Industries', 'Swiggy'])
    await user.selectOptions(screen.getByLabelText('Then sort by'), 'size')
    // Score ties at 50 are now broken by size: large, mid, small.
    expect(screen.getByRole('button', { name: 'Sort by Score (of 100)' })).toHaveTextContent('▼1')
    await user.click(screen.getByRole('button', { name: 'Score, high first. Press to reverse' }))
    expect(names()[0]).toBe('Nestle India')
    await user.click(screen.getByRole('button', { name: 'Score, low first. Press to reverse' }))
    await user.click(screen.getByRole('button', { name: 'Stop sorting by Score' }))
    expect(names()).toEqual(['Vedanta', 'KPIT Technologies', 'PI Industries', 'Swiggy', 'Nestle India'])
    expect(screen.getByRole('button', { name: 'Size (large, mid, small), large first. Press to reverse' })).toBeInTheDocument()
    await user.selectOptions(screen.getByLabelText('Then sort by'), 'name')
    await user.selectOptions(screen.getByLabelText('Then sort by'), 'traded')
    await user.selectOptions(screen.getByLabelText('Then sort by'), 'price')
    expect(screen.queryByLabelText('Then sort by')).toBeNull()
    expect(screen.getByRole('button', { name: 'Name, A to Z. Press to reverse' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Reset' }))
    expect(screen.getByRole('button', { name: 'Verdict, Buy first. Press to reverse' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Score, high first. Press to reverse' })).toBeInTheDocument()
  })
})

describe('NiftyMove', () => {
  it('calls a stock that swings more than Nifty sharper, and one that swings less calmer', () => {
    const { unmount } = render(<NiftyMove stock={wave(2)} nifty={wave(1)} />)
    expect(screen.getByText(/expect sharper falls than the market/)).toBeInTheDocument()
    unmount()
    const { unmount: u2 } = render(<NiftyMove stock={wave(0.1)} nifty={wave(0.2)} />)
    expect(screen.getByText(/calmer than the market/)).toBeInTheDocument()
    expect(screen.queryByRole('table')).toBeNull()
    u2()
    render(<NiftyMove stock={wave(1)} nifty={wave(1)} />)
    expect(screen.getByText(/swings/)).not.toHaveTextContent(/sharper|calmer/)
  })
  it('lists Nifty falls with what the stock did, gains in green', () => {
    const nifty = MOCK_DAILY_NIFTY
    const stock = nifty.map((c, i) => ({ ...c, close: i >= 58 && i < 72 ? c.close * 1.5 : c.close }))
    render(<NiftyMove stock={stock} nifty={nifty} />)
    const table = screen.getByRole('table', { name: 'Nifty falls of 10% or more' })
    expect(within(table).getAllByRole('row').length).toBeGreaterThan(1)
    expect(table.querySelector('.gain')).not.toBeNull()
  })
  it('says when there is too little to compare', () => {
    render(<NiftyMove stock={[]} nifty={[]} />)
    expect(screen.getByText('Not enough shared history with Nifty to compare.')).toBeInTheDocument()
  })
})

describe('RecoveryTable', () => {
  it('shows each period, with a dash where a year has not passed', () => {
    const rows = recovery(2, 1, 4, 50).map((r, i) => (i === 0 ? { ...r, rose20Pct: null } : r))
    render(<RecoveryTable label="Own" rows={rows} />)
    const table = screen.getByRole('table', { name: 'Own' })
    expect(within(table).getAllByRole('row')[1]).toHaveTextContent('Last 3 years21 of 214.0 mo0.8 mo1.3 yrs–')
  })
  it('says when there is no earlier fall', () => {
    render(<RecoveryTable label="Own" rows={[]} />)
    expect(screen.getByText('No earlier fall of this size.')).toBeInTheDocument()
  })
})

describe('PlanBox', () => {
  it('names the Nifty level for a Watch, or the rule when there is no market history', () => {
    const { unmount } = render(<PlanBox screen={MOCK_SCREEN} row={kpit} verdict="watch" />)
    expect(screen.getByText(/Nifty falls to about/)).toHaveTextContent(/today/)
    unmount()
    render(<PlanBox screen={{ ...MOCK_SCREEN, marketSeries: [] }} row={kpit} verdict="watch" />)
    expect(screen.getByText(/Nifty falls to about/)).toHaveTextContent('15% below its high (15% below its 1-year high) while')
  })
  it('says why not for a steady stock that has not fallen far enough, or with no reason given', () => {
    const { unmount } = render(<PlanBox screen={MOCK_SCREEN} row={{ ...kpit, level: 20 }} verdict="avoid" />)
    expect(screen.getByText('It has not fallen 25% yet.')).toBeInTheDocument()
    unmount()
    render(<PlanBox screen={MOCK_SCREEN} row={{ ...kpit, quality: { ...kpit.quality, passes: false, reasons: [] } }} verdict="avoid" />)
    expect(screen.getByText(/The business is not steady\. Only steady/)).toBeInTheDocument()
  })
})

describe('StockPanel', () => {
  it('shows dashes when there are no odds, and why prices failed', async () => {
    vi.spyOn(api, 'getPrices').mockRejectedValue(new Error('Prices are down'))
    render(<StockPanel screen={{ ...MOCK_SCREEN, odds: [] }} row={kpit} verdict="watch" score={{ pct: 0, low: 0, high: 0, events: 0 }} />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Prices are down')
    expect(screen.getAllByText('–').length).toBeGreaterThanOrEqual(3)
    expect(screen.getAllByText('No earlier fall of this size.')).toHaveLength(1)
  })
})

describe('TodayCall', () => {
  it('counts several Buys and several watch-list stocks', async () => {
    const { TodayCall } = await import('./TodayCall')
    const rows = MOCK_SCREEN.rows.map((r) => ({ ...r, confidence: 'high' as const }))
    const { unmount } = render(<TodayCall screen={{ ...MOCK_SCREEN, market: 'deep', rows }} />)
    expect(screen.getByRole('heading')).toHaveTextContent('5 stocks qualify.')
    unmount()
    const steady = MOCK_SCREEN.rows.map((r) => ({ ...r, quality: kpit.quality }))
    render(<TodayCall screen={{ ...MOCK_SCREEN, rows: steady, marketSeries: [] }} />)
    expect(screen.getByRole('heading')).toHaveTextContent('4 steady businesses on the watch list.')
    expect(screen.queryByRole('meter')).toBeNull()
  })
})

describe('TrackRecord', () => {
  it('shows nothing before any Buy has a full year behind it', () => {
    const { container } = render(<TrackRecord signals={[]} />)
    expect(container).toBeEmptyDOMElement()
  })
})

describe('Recommendations', () => {
  it('shows the first 50 rows, and all of them on request', async () => {
    const user = userEvent.setup()
    const rows = Array.from({ length: 60 }, (_, i) => ({ ...kpit, symbol: `S${i}`, name: `Stock ${i}` }))
    render(<Recommendations screen={{ ...MOCK_SCREEN, rows }} />)
    const list = screen.getByRole('list', { name: 'Recommendations' })
    expect(within(list).getAllByRole('listitem')).toHaveLength(50)
    await user.click(screen.getByRole('button', { name: 'Show all 60' }))
    expect(within(list).getAllByRole('listitem')).toHaveLength(60)
    await user.click(screen.getByRole('button', { name: 'Show the first 50' }))
    expect(within(list).getAllByRole('listitem')).toHaveLength(50)
  })
})
