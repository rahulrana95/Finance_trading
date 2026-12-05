import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { api, resetMockApi } from '../../api'
import { MOCK_MARKET, MOCK_SCREEN } from '../../api/mock/data'
import { ApiError, type Signal } from '../../api/types'
import { MarketChart } from './MarketChart'
import { PastSignals, signalValue } from './PastSignals'
import { RecoveryOdds } from './RecoveryOdds'
import { SignalChart } from './SignalChart'

afterEach(() => {
  vi.restoreAllMocks()
  resetMockApi()
})
const titan = MOCK_SCREEN.signals[0] as Signal

describe('RecoveryOdds', () => {
  it('shows the chance of each rise for the chosen fall, market and stocks', async () => {
    const user = userEvent.setup()
    render(<RecoveryOdds screen={MOCK_SCREEN} />)
    const table = screen.getByRole('table', { name: 'Chance of a rise' })
    expect(within(table).getAllByRole('row')).toHaveLength(6)
    expect(screen.getByLabelText('Whole market (Nifty)')).toHaveValue('fine')
    expect(screen.getByText(/900 past falls like this since 2016/)).toBeInTheDocument()
    const twenty = within(table).getByText('+20%').closest('tr')!
    expect(twenty).toHaveTextContent('47%')
    await user.selectOptions(screen.getByLabelText('Whole market (Nifty)'), 'deep')
    await user.selectOptions(screen.getByLabelText('Stock is down at least'), '40')
    await user.selectOptions(screen.getByLabelText('Stocks'), 'all')
    expect(screen.getByText(/120 past falls like this/)).toBeInTheDocument()
    expect(within(table).getByText('+20%').closest('tr')).toHaveTextContent('78%')
    expect(screen.getByText(/After a year 96% were higher/)).toBeInTheDocument()
  })
  it('shows dashes when there is no past fall like this', () => {
    render(<RecoveryOdds screen={{ ...MOCK_SCREEN, odds: [] }} />)
    expect(within(screen.getByRole('table')).getAllByText('–')).toHaveLength(20)
    expect(screen.queryByText(/After a year/)).toBeNull()
  })
})

describe('MarketChart', () => {
  it('shades deep falls and marks signal days', () => {
    const { container } = render(<MarketChart series={MOCK_MARKET} signals={MOCK_SCREEN.signals} selected="2020-03-23" />)
    expect(container.querySelectorAll('.chart-band')).toHaveLength(1)
    expect(container.querySelectorAll('.chart-dot')).toHaveLength(3)
    expect(container.querySelectorAll('.chart-dot.on')).toHaveLength(1)
    expect(screen.getByText(/2019 to 2022/)).toBeInTheDocument()
  })
  it('says when there is too little history', () => {
    render(<MarketChart series={[]} signals={[]} />)
    expect(screen.getByText('Not enough market history to draw.')).toBeInTheDocument()
  })
})

describe('SignalChart', () => {
  it('draws the price around the buy with the target line', async () => {
    const getPrices = vi.spyOn(api, 'getPrices')
    const { container } = render(<SignalChart signal={titan} />)
    expect(await screen.findByRole('img', { name: 'Titan price around the signal' })).toBeInTheDocument()
    expect(getPrices).toHaveBeenCalledWith('TITAN', '2019-12-24', '2021-03-28')
    expect(container.querySelector('.chart-target')).not.toBeNull()
    expect(screen.getByText(/Rose \+35% within 3 months, \+61% within 6 and \+96% within a year; the lowest point in that year was -4%/)).toBeInTheDocument()
  })
  it('says when there are no prices, or why they failed', async () => {
    vi.spyOn(api, 'getPrices').mockResolvedValueOnce([])
    const { unmount } = render(<SignalChart signal={titan} />)
    expect(await screen.findByText('No prices to draw.')).toBeInTheDocument()
    unmount()
    vi.spyOn(api, 'getPrices').mockRejectedValueOnce(new ApiError('Unknown stock X', 'not_found'))
    render(<SignalChart signal={{ ...titan, day: '2030-01-01' }} />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Unknown stock X')
  })
})

describe('PastSignals', () => {
  it('counts signals by period, lists them, filters and opens a chart', async () => {
    const user = userEvent.setup()
    render(<PastSignals screen={MOCK_SCREEN} />)
    expect(screen.getByRole('heading', { name: 'Past signals (3)' })).toBeInTheDocument()
    const periods = screen.getByRole('list', { name: 'Signals by period' })
    expect(periods).toHaveTextContent('Last 5 years: 1 signals in 1 separate market falls; 0 of 0')
    expect(periods).toHaveTextContent('Last 10 years: 3 signals in 2 separate market falls; 2 of 2')
    const table = screen.getByRole('table', { name: 'Past signals' })
    expect(within(table).getAllByRole('row')[1]).toHaveTextContent('Nestle India')
    await user.click(within(table).getByRole('button', { name: /Best in a year/ }))
    expect(within(table).getAllByRole('row')[1]).toHaveTextContent('KPIT Technologies')
    await user.click(screen.getByLabelText('Only signals from steady, growing businesses'))
    expect(screen.getByRole('heading', { name: 'Past signals (4)' })).toBeInTheDocument()
    await user.click(within(screen.getByText('Titan').closest('tr')!).getByRole('button', { name: 'Show' }))
    expect(await screen.findByRole('img', { name: 'Titan price around the signal' })).toBeInTheDocument()
  })
  it('shows 15 signals at first and all of them on request', async () => {
    const user = userEvent.setup()
    const many = Array.from({ length: 20 }, (_, i) => ({ ...titan, symbol: `S${i}`, day: `2020-03-${String(i + 1).padStart(2, '0')}` }))
    render(<PastSignals screen={{ ...MOCK_SCREEN, signals: many }} />)
    const table = screen.getByRole('table', { name: 'Past signals' })
    expect(within(table).getAllByRole('row')).toHaveLength(16)
    await user.click(screen.getByRole('button', { name: 'Show all 20' }))
    expect(within(table).getAllByRole('row')).toHaveLength(21)
    await user.click(screen.getByRole('button', { name: 'Show the first 15' }))
    expect(within(table).getAllByRole('row')).toHaveLength(16)
  })
  it('says when there is no past signal', () => {
    render(<PastSignals screen={{ ...MOCK_SCREEN, signals: [] }} />)
    expect(screen.getByText('No past signal.')).toBeInTheDocument()
  })
  it('sorts each column by its value, with unknown rises last', () => {
    const open = MOCK_SCREEN.signals[3] as Signal
    expect(signalValue(titan, 'day')).toBe('2020-03-23')
    expect(signalValue(titan, 'name')).toBe('Titan')
    expect(signalValue(titan, 'below')).toBe(41.2)
    expect(signalValue(titan, 'market')).toBe(38.1)
    expect(signalValue(titan, 'rise3')).toBe(35.1)
    expect(signalValue(titan, 'rise6')).toBe(61)
    expect(signalValue(titan, 'rise12')).toBe(96.4)
    expect(signalValue(titan, 'worst')).toBe(-4.1)
    expect([signalValue(open, 'rise3'), signalValue(open, 'rise6'), signalValue(open, 'rise12'), signalValue(open, 'worst')]).toEqual([-999, -999, -999, -999])
  })
})
