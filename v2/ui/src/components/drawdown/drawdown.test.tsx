import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { api, resetMockApi } from '../../api'
import { MOCK_DAILY_NIFTY, MOCK_DAILY_STOCK, MOCK_SCREEN, recovery } from '../../api/mock/data'
import type { DayClose, ScreenRow } from '../../api/types'
import { addDays } from '../../lib/signals'
import { NiftyMove } from './NiftyMove'
import { PlanBox } from './PlanBox'
import { Recommendations } from './Recommendations'
import { RecoveryTable } from './RecoveryTable'
import { StockChart } from './StockChart'
import { StockPanel } from './StockPanel'
import { TrackRecord } from './TrackRecord'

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
  it('draws a flat stock with no Nifty line, and says when there is nothing to draw', () => {
    const flat = MOCK_DAILY_STOCK.map((c) => ({ ...c, close: 10 }))
    const { container } = render(<StockChart name="Flat" stock={flat} nifty={[]} />)
    expect(container.querySelector('.line-nifty')).toBeNull()
    expect(screen.queryByText(/Nifty: ₹100/)).toBeNull()
    render(<StockChart name="None" stock={[]} nifty={[]} />)
    expect(screen.getByText('No price history to draw.')).toBeInTheDocument()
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
