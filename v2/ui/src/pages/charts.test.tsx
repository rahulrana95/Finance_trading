import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { App } from '../App'
import { api, resetMockApi } from '../api'
import { DEMO_EMAIL, MOCK_BAR_COUNT } from '../api/mock/data'
import { ApiError, type NewSnapshot } from '../api/types'
import { fake } from '../test/fakeChart'

function openSignedIn(route: string) {
  sessionStorage.setItem('steady.session', JSON.stringify({ email: DEMO_EMAIL }))
  render(
    <MemoryRouter initialEntries={[route]}>
      <App />
    </MemoryRouter>,
  )
  return userEvent.setup()
}
const stubDownload = () => {
  Object.assign(URL, { createObjectURL: vi.fn(() => 'blob:x'), revokeObjectURL: vi.fn() })
  return vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined)
}
const ready = () => screen.findByText(/Delayed · Sample data/)
const addScreen = (user: ReturnType<typeof userEvent.setup>) => user.click(screen.getByRole('button', { name: 'Add what is on screen' }))

beforeEach(() => resetMockApi())
afterEach(() => {
  vi.restoreAllMocks()
  vi.useRealTimers()
})

describe('live charts', () => {
  it('shows Nifty by day with the last price and its change, from the nav', async () => {
    openSignedIn('/charts')
    await ready()
    expect(screen.getByRole('heading', { name: 'Nifty 50' })).toBeInTheDocument()
    expect(screen.getByText(/^[+-]\d+\.\d\d%$/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Day' })).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByText(/^Checked/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Live charts' })).toHaveClass('on')
    expect(fake.data).toHaveLength(MOCK_BAR_COUNT)
  })
  it('finds a stock and switches symbol and interval', async () => {
    const user = openSignedIn('/charts')
    await ready()
    await user.type(screen.getByLabelText('Find a symbol'), 'reli')
    const select = screen.getByLabelText('Symbol')
    expect(within(select).getAllByRole('option').map((o) => o.getAttribute('value'))).toEqual(['^NSEI', 'RELIANCE.NS'])
    await user.selectOptions(select, 'RELIANCE.NS')
    expect(await screen.findByRole('heading', { name: 'Reliance Industries' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: '5 min' }))
    await waitFor(() => expect(screen.getByRole('button', { name: '5 min' })).toHaveAttribute('aria-pressed', 'true'))
  })
  it('shows a fall in red', async () => {
    const bar = { t: 1, o: 1, h: 1, l: 1, c: 100, v: 1 }
    vi.spyOn(api, 'getCandles').mockResolvedValue({ symbol: '^NSEI', interval: '1d', source: 'Sample data', live: false, candles: [bar, { ...bar, t: 2, c: 99 }] })
    openSignedIn('/charts')
    expect(await screen.findByText('-1.00%')).toHaveClass('loss')
  })
  it('names an unknown symbol and shows the server’s reason', async () => {
    openSignedIn('/charts?s=FOO&i=bogus')
    expect(await screen.findByRole('alert')).toHaveTextContent('Unknown symbol FOO')
    expect(screen.getByRole('heading', { name: 'FOO' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Day' })).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByRole('button', { name: 'Add what is on screen' })).toBeDisabled()
  })
  it('marks a live feed, asks again on its timer, and keeps the chart when a reload fails', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    const real = api.getCandles
    const spy = vi.spyOn(api, 'getCandles').mockImplementation(async (s, i) => ({ ...(await real(s, i)), live: true, source: 'Dhan' }))
    openSignedIn('/charts?i=1m')
    expect(await screen.findByText('Live · Dhan')).toBeInTheDocument()
    spy.mockRejectedValueOnce(new ApiError('Feed down', '503'))
    await act(async () => {
      await vi.advanceTimersByTimeAsync(15_000)
    })
    expect(spy).toHaveBeenCalledTimes(2)
    expect(screen.getByRole('alert')).toHaveTextContent('Feed down')
    expect(screen.getByText(/^\+\d+\.\d\d%$/)).toHaveClass('gain')
    expect(screen.getByText('Live · Dhan')).toBeInTheDocument()
  })
  it('records periods by dragging, and by taking what is on screen', async () => {
    const user = openSignedIn('/charts')
    await ready()
    await user.click(screen.getByRole('button', { name: 'Record' }))
    expect(screen.getByText(/Record is on/)).toBeInTheDocument()
    const layer = screen.getByTestId('record-layer')
    fireEvent.pointerDown(layer, { clientX: 100 })
    fireEvent.pointerMove(layer, { clientX: 140 })
    fireEvent.pointerUp(layer)
    expect(await screen.findByRole('heading', { name: 'Recorded periods (1)' })).toBeInTheDocument()
    expect(screen.getAllByRole('row', { name: /Period 1/ })[0]).toHaveTextContent('5')
    await addScreen(user)
    expect(screen.getByRole('heading', { name: 'Recorded periods (2)' })).toBeInTheDocument()
    fake.range = { from: 5, to: 6 }
    await addScreen(user)
    expect(screen.getAllByRole('row', { name: /Period 3/ })[0]).toHaveTextContent(/1–/)
    await user.click(screen.getByRole('button', { name: 'Remove period 3' }))
    fake.range = { from: 9999, to: 9999 }
    await addScreen(user)
    expect(screen.getByRole('heading', { name: 'Recorded periods (2)' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: '● Recording' }))
    expect(screen.queryByTestId('record-layer')).toBeNull()
  })
})

describe('record panel', () => {
  it('shows every value of the picked period with its settings, and downloads them', async () => {
    const click = stubDownload()
    const user = openSignedIn('/charts')
    await ready()
    expect(screen.getByText(/No periods yet/)).toBeInTheDocument()
    await addScreen(user)
    await addScreen(user)
    expect(screen.getByText(/Settings: EMA\(9, 21, 200\) · VOL\(5, 10, 20\) · RSI\(14\) · MACD\(12, 26, 9\)/)).toBeInTheDocument()
    const table = screen.getByRole('table', { name: 'Recorded values' })
    expect(within(table).getByRole('columnheader', { name: 'MACD(12,26,9).macd' })).toBeInTheDocument()
    expect(within(table).getAllByRole('row')).toHaveLength(301)
    expect(screen.getByText(/Showing the first 300 of 400 bars/)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Period 2' }))
    expect(screen.getByRole('heading', { name: 'Period 2: every value' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Remove period 1' }))
    expect(screen.getByRole('heading', { name: 'Period 1: every value' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Download CSV' }))
    expect(click).toHaveBeenCalledOnce()
    await user.click(screen.getByRole('button', { name: 'Clear all' }))
    expect(screen.getByText(/No periods yet/)).toBeInTheDocument()
  })
  it('falls back to the last period when the one it showed is gone, and follows indicator changes', async () => {
    const user = openSignedIn('/charts')
    await ready()
    await addScreen(user)
    await addScreen(user)
    await user.click(screen.getByRole('button', { name: 'Period 2' }))
    await user.click(screen.getByRole('button', { name: 'Clear all' }))
    await addScreen(user)
    expect(screen.getByRole('heading', { name: 'Period 1: every value' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'MACD' }))
    await user.click(screen.getByRole('button', { name: 'EMA' }))
    await user.click(screen.getByRole('button', { name: 'VOL' }))
    await user.click(screen.getByRole('button', { name: 'RSI' }))
    expect(screen.getByText(/Settings: no indicators/)).toBeInTheDocument()
  })
  it('needs a name, refuses more bars than a recording holds, and reports a failed save', async () => {
    const user = openSignedIn('/charts')
    await ready()
    await addScreen(user)
    await user.click(screen.getByRole('button', { name: 'Save recording' }))
    expect(screen.getByRole('alert')).toHaveTextContent('Give the recording a name.')
    vi.spyOn(api, 'saveSnapshot').mockRejectedValueOnce(new ApiError('Too big', '422'))
    await user.type(screen.getByLabelText('Recording name'), 'x')
    await user.click(screen.getByRole('button', { name: 'Save recording' }))
    expect(await screen.findByText('Too big')).toBeInTheDocument()
    for (let i = 0; i < 12; i++) await addScreen(user)
    expect(screen.getByRole('button', { name: 'Save recording' })).toBeDisabled()
    expect(screen.getByText(/That is 5200 bars/)).toBeInTheDocument()
  })
  it('saves the periods with their settings and opens them for analysis', async () => {
    const save = vi.spyOn(api, 'saveSnapshot')
    const user = openSignedIn('/charts')
    await ready()
    await addScreen(user)
    await user.type(screen.getByLabelText('Recording name'), '  MACD up from 0 ')
    await user.type(screen.getByLabelText('Recording note'), 'Daily')
    await user.click(screen.getByRole('button', { name: 'Save recording' }))
    expect(await screen.findByText(/Saved “MACD up from 0”/)).toBeInTheDocument()
    const sent = save.mock.calls[0]![0]
    expect(sent).toMatchObject({ name: 'MACD up from 0', symbol: '^NSEI', interval: '1d', note: 'Daily' })
    expect(sent.body.columns).toHaveLength(6 + 4)
    expect(sent.body.periods[0]!.rows).toHaveLength(MOCK_BAR_COUNT)
    expect(screen.getByLabelText('Recording name')).toHaveValue('')
    await user.click(screen.getByRole('link', { name: 'Analyse it' }))
    expect(await screen.findByRole('heading', { name: 'MACD up from 0' })).toBeInTheDocument()
  })
})

const snapshot = (over: Partial<NewSnapshot> = {}): NewSnapshot => ({
  name: 'MACD crosses',
  symbol: '^NSEI',
  interval: '1d',
  note: 'Looking for MACD going up through 0',
  body: {
    indicators: [{ name: 'MACD', params: [12, 26, 9], figures: ['dif', 'macd'] }],
    columns: ['time', 'open', 'high', 'low', 'close', 'volume', 'MACD(12,26,9).dif', 'MACD(12,26,9).macd'],
    periods: [
      { start: Date.UTC(2026, 0, 1), end: Date.UTC(2026, 0, 3), rows: [[Date.UTC(2026, 0, 1), 1, 1, 1, 100, 1, -2, 1], [Date.UTC(2026, 0, 2), 1, 1, 1, 110, 1, 1, -1]] },
      { start: Date.UTC(2026, 1, 1), end: Date.UTC(2026, 1, 2), rows: [[Date.UTC(2026, 1, 1), 1, 1, 1, 100, 1, 3, 2], [Date.UTC(2026, 1, 2), 1, 1, 1, 90, 1, -1, 2]] },
    ],
  },
  ...over,
})

describe('recordings', () => {
  it('says how to start when there are none', async () => {
    openSignedIn('/recordings')
    expect(await screen.findByText(/Nothing recorded yet/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Open the chart' })).toHaveAttribute('href', '/charts')
  })
  it('compares the MACD line across periods: crossings, average and every value', async () => {
    await api.saveSnapshot(snapshot())
    const user = openSignedIn('/recordings')
    expect(await screen.findByRole('heading', { name: 'MACD crosses' })).toBeInTheDocument()
    expect(screen.getByText('Looking for MACD going up through 0')).toBeInTheDocument()
    expect(screen.getByText(/dif is the MACD line/)).toBeInTheDocument()
    expect(screen.getByLabelText('Value to compare')).toHaveDisplayValue('MACD(12,26,9).dif')
    const cmp = screen.getByRole('table', { name: 'Compare periods' })
    const [, one, two, avg] = within(cmp).getAllByRole('row')
    const cells = (row: HTMLElement | undefined) => within(row!).getAllByRole('cell').map((c) => c.textContent)
    expect(cells(one)).toEqual(['1', '-2', '1', '3', '-2', '1', '-0.5', '1', '0', '100%'])
    expect(cells(two)).toEqual(['2', '3', '-1', '-4', '-1', '3', '1', '0', '1', '0%'])
    expect(cells(avg)).toEqual(['Average', '0.5', '0', '-0.5', '-1.5', '2', '0.25', '0.5', '0.5', '50%'])
    expect(screen.getByRole('row', { name: /^1 1 Jan 2026/ })).toHaveTextContent('+10.00%')
    await user.selectOptions(screen.getByLabelText('Value to compare'), 'close')
    expect(within(cmp).getAllByRole('row')[1]).toHaveTextContent(/^1100110/)
    const values = screen.getByRole('table', { name: 'Period values' })
    expect(within(values).getByRole('row', { name: /^close/ })).toHaveTextContent(/^close100110/)
    await user.click(screen.getByRole('button', { name: '2' }))
    expect(within(screen.getByRole('table', { name: 'Period values' })).getByRole('row', { name: /^close/ })).toHaveTextContent(/^close10090/)
  })
  it('opens the one asked for, with prices only and no periods', async () => {
    await api.saveSnapshot(snapshot())
    const other = await api.saveSnapshot(snapshot({ name: 'Bare', note: '', body: { indicators: [], columns: ['time', 'open', 'high', 'low', 'close', 'volume'], periods: [] } }))
    const user = openSignedIn(`/recordings?id=${other.id}`)
    expect(await screen.findByRole('heading', { name: 'Bare' })).toBeInTheDocument()
    expect(screen.getByText('Settings: prices only')).toBeInTheDocument()
    expect(screen.getByLabelText('Value to compare')).toHaveDisplayValue('close')
    expect(screen.queryByRole('table', { name: 'Period values' })).toBeNull()
    await api.saveSnapshot(snapshot({ name: 'One bar', body: { ...snapshot().body, periods: [{ start: 1, end: 1, rows: [[1, 1, 1, 1, 5, 1, 0, 0]] }] } }))
    await user.click(screen.getByRole('button', { name: /MACD crosses/ }))
    expect(await screen.findByRole('heading', { name: 'MACD crosses' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /One bar/ })).toBeNull()
  })
  it('has no move for a period of one bar', async () => {
    await api.saveSnapshot(snapshot({ name: 'One bar', body: { ...snapshot().body, periods: [{ start: 1, end: 1, rows: [[1, 1, 1, 1, 5, 1, 0, 0]] }] } }))
    openSignedIn('/recordings')
    await screen.findByRole('heading', { name: 'One bar' })
    expect(screen.getByRole('row', { name: /^1 1 Jan 1970/ })).toHaveTextContent(/1–0\.00%$/)
  })
  it('downloads and deletes a recording after asking, and reports a failed delete', async () => {
    const click = stubDownload()
    await api.saveSnapshot(snapshot())
    const user = openSignedIn('/recordings')
    await screen.findByRole('heading', { name: 'MACD crosses' })
    await user.click(screen.getByRole('button', { name: 'Download CSV' }))
    expect(click).toHaveBeenCalledOnce()
    await user.click(screen.getByRole('button', { name: 'Delete' }))
    vi.spyOn(api, 'deleteSnapshot').mockRejectedValueOnce(new ApiError('Busy', '500'))
    await user.click(screen.getByRole('button', { name: 'Yes, delete it' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Busy')
    await user.click(screen.getByRole('button', { name: 'Yes, delete it' }))
    expect(await screen.findByText(/Nothing recorded yet/)).toBeInTheDocument()
  })
})
