import { cleanup, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { App } from './App'
import { api, resetMockApi } from './api'
import { DEMO_EMAIL, DEMO_PASSWORD, MOCK_SCREEN } from './api/mock/data'
import { ApiError } from './api/types'

function open(route = '/') {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <App />
    </MemoryRouter>,
  )
}
async function signIn(user = userEvent.setup()) {
  await user.type(screen.getByLabelText('Email'), DEMO_EMAIL)
  await user.type(screen.getByLabelText('Password'), DEMO_PASSWORD)
  await user.click(screen.getByRole('button', { name: 'Sign in' }))
  return user
}
async function openSignedIn(route: string) {
  sessionStorage.setItem('steady.session', JSON.stringify({ email: DEMO_EMAIL }))
  open(route)
  return userEvent.setup()
}

beforeEach(() => resetMockApi())
afterEach(() => vi.unstubAllGlobals())

describe('sign in', () => {
  it('sends you to sign in when there is no session', () => {
    open('/algos/drawdown-reversion')
    expect(screen.getByRole('heading', { name: 'Sign in' })).toBeInTheDocument()
  })
  it('shows field messages for empty fields and sends nothing (U01)', async () => {
    open('/sign-in')
    await userEvent.setup().click(screen.getByRole('button', { name: 'Sign in' }))
    expect(screen.getByText('Enter your email.')).toBeInTheDocument()
    expect(screen.getByText('Enter your password.')).toBeInTheDocument()
    expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true')
  })
  it('rejects something that is not an email', async () => {
    open('/sign-in')
    const user = userEvent.setup()
    await user.type(screen.getByLabelText('Email'), 'not-an-email')
    await user.type(screen.getByLabelText('Password'), 'x')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))
    expect(screen.getByText('That does not look like an email address.')).toBeInTheDocument()
  })
  it('shows one generic error and clears the password when it is wrong (U02)', async () => {
    open('/sign-in')
    const user = userEvent.setup()
    await user.type(screen.getByLabelText('Email'), DEMO_EMAIL)
    await user.type(screen.getByLabelText('Password'), 'wrong')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Email or password is not right.')
    expect(screen.getByLabelText('Password')).toHaveValue('')
  })
  it('signs in, lands on the algo, keeps the session, and signs out (U03)', async () => {
    const view = open('/algos/drawdown-reversion')
    const user = await signIn()
    expect(await screen.findByRole('heading', { name: 'Drawdown Reversion' })).toBeInTheDocument()
    view.unmount()
    open('/algos/drawdown-reversion')
    expect(await screen.findByRole('heading', { name: 'Drawdown Reversion' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Sign out' }))
    expect(screen.getByRole('heading', { name: 'Sign in' })).toBeInTheDocument()
  })
  it('skips the sign-in page when already signed in, and sends every other address to the algo', async () => {
    await openSignedIn('/sign-in')
    expect(await screen.findByRole('heading', { name: 'Drawdown Reversion' })).toBeInTheDocument()
    cleanup()
    for (const old of ['/stocks', '/ideas', '/trades', '/runs', '/settings', '/screener']) {
      await openSignedIn(old)
      expect(await screen.findByRole('heading', { name: 'Drawdown Reversion' })).toBeInTheDocument()
      expect(screen.getAllByRole('link', { name: 'Drawdown Reversion' })).toHaveLength(1)
      cleanup()
    }
  })
})

describe('drawdown reversion', () => {
  const deep = (): typeof MOCK_SCREEN => ({
    ...MOCK_SCREEN, market: 'deep', marketBelowPct: 17.3,
    rows: MOCK_SCREEN.rows.map((r, i) => ({ ...r, confidence: i === 1 ? 'high' : i === 4 ? 'medium' : 'low', evidence: r.evidence.map((e) => ({ ...e, met: i === 1 })) })),
  })
  it('says there is no high-confidence buy today, and why', async () => {
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByText('Market not in a fall')).toBeInTheDocument()
    expect(screen.getByText(/Nifty is 2.1% below its 1-year high\. The market is not/)).toHaveTextContent('coin toss')
    expect(screen.getByRole('heading', { name: 'High-confidence buys today (0)' })).toBeInTheDocument()
    expect(screen.getByText('None today. Nifty is 2.1% below its 1-year high.')).toBeInTheDocument()
    expect(screen.getByText(/0 stocks at medium confidence and 5 at low/)).toBeInTheDocument()
    expect(screen.getByRole('list', { name: 'About this page' })).toHaveTextContent('not real time. Latest price: 17 Nov 2026.')
    expect(screen.getByText(/prices for 499 of 501 stocks/)).toBeInTheDocument()
  })
  it('lists the fallen stocks with confidence, odds and the evidence behind them', async () => {
    const user = await openSignedIn('/algos/drawdown-reversion')
    const fallen = await screen.findByRole('table', { name: 'Stocks in a deep fall' })
    expect(within(fallen).getAllByRole('row')).toHaveLength(6)
    const kpit = within(fallen).getByText('KPIT Technologies').closest('tr')!
    expect(kpit).toHaveTextContent('Low')
    expect(kpit).toHaveTextContent('59.0%')
    expect(kpit).toHaveTextContent('32%')
    expect(kpit).toHaveTextContent('35%')
    expect(kpit).toHaveTextContent('50%')
    expect(kpit).toHaveTextContent('Steady, growing')
    expect(kpit).toHaveTextContent('Revenue +18%/yr, profit +21%/yr')
    expect(within(fallen).getByText('Vedanta').closest('tr')).toHaveTextContent('Profit fell 10% or more in a year')
    expect(kpit).toHaveTextContent('5 of 7 higher after a year')
    await user.click(within(kpit).getByRole('button', { name: 'Evidence' }))
    const why = within(fallen).getByRole('cell', { name: 'Evidence for KPIT Technologies' })
    expect(within(why).getByText(/a market-wide fall starts at 10%/)).toBeInTheDocument()
    expect(within(why).getAllByLabelText('No')).toHaveLength(4)
    expect(within(why).getAllByLabelText('Yes')).toHaveLength(2)
    await user.click(within(kpit).getByRole('button', { name: 'Hide evidence' }))
    expect(within(fallen).queryByRole('cell', { name: 'Evidence for KPIT Technologies' })).toBeNull()
    expect(within(fallen).getByText(/Fell 62% in one day/)).toBeInTheDocument()
    expect(within(screen.getByRole('table', { name: 'Chance of a rise' })).getAllByRole('row')).toHaveLength(6)
    expect(screen.getByRole('heading', { name: 'Past signals (3)' })).toBeInTheDocument()
  })
  it('filters by fall size and search, and sorts by column', async () => {
    const user = await openSignedIn('/algos/drawdown-reversion')
    await user.selectOptions(await screen.findByLabelText('Fell at least'), '40')
    expect(screen.getByRole('heading', { name: 'Stocks in a deep fall today (4)' })).toBeInTheDocument()
    const fallen = screen.getByRole('table', { name: 'Stocks in a deep fall' })
    expect(within(fallen).getAllByRole('row')[1]).toHaveTextContent('Vedanta')
    await user.click(within(fallen).getByRole('button', { name: /^Stock/ }))
    expect(within(fallen).getAllByRole('row')[1]).toHaveTextContent('KPIT Technologies')
    await user.click(within(fallen).getByRole('button', { name: /Price/ }))
    expect(within(fallen).getAllByRole('row')[1]).toHaveTextContent('PI Industries')
    await user.click(within(fallen).getByRole('button', { name: /Business/ }))
    expect(within(fallen).getAllByRole('row')[1]).toHaveTextContent('KPIT Technologies')
    await user.click(screen.getByLabelText('Only steady, growing businesses'))
    expect(screen.getByRole('heading', { name: 'Stocks in a deep fall today (1)' })).toBeInTheDocument()
    await user.type(screen.getByLabelText('Find'), 'zzz')
    expect(screen.getByText('No stock matches.')).toBeInTheDocument()
  })
  it('shows high-confidence buys with their evidence in a deep market fall', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: false, error: null, screen: deep() })
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByText('Deep market fall')).toBeInTheDocument()
    expect(screen.getByText(/Nifty is 17.3% below/)).toHaveTextContent('worked best')
    expect(screen.getByRole('heading', { name: 'High-confidence buys today (1)' })).toBeInTheDocument()
    const pick = screen.getByRole('group', { name: 'Pick KPIT Technologies' })
    expect(pick).toHaveTextContent('After 120 similar falls: 60% rose 10% within 3 months, 63% rose 20% within 6 months and 78% within a year; 34% fell another 20% first.')
    expect(within(pick).getAllByLabelText('Yes')).toHaveLength(6)
    const fallen = screen.getByRole('table', { name: 'Stocks in a deep fall' })
    expect(within(fallen).getAllByRole('row')[1]).toHaveTextContent('KPIT Technologies')
    expect(within(fallen).getByText('Medium')).toBeInTheDocument()
  })
  it('names a plain market fall, and shows dashes when there are no odds or rows', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: false, error: null, screen: { ...deep(), market: 'down', odds: [] } })
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByText('Market in a fall')).toBeInTheDocument()
    expect(screen.getByRole('group', { name: 'Pick KPIT Technologies' })).toHaveTextContent('After 0 similar falls: – rose 10%')
    cleanup()
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: false, error: null, screen: { ...MOCK_SCREEN, rows: [] } })
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByText('No stock matches.')).toBeInTheDocument()
    expect(screen.getByRole('list', { name: 'About this page' })).not.toHaveTextContent('Latest price')
  })
  it('screens again on demand', async () => {
    const user = await openSignedIn('/algos/drawdown-reversion')
    const start = vi.spyOn(api, 'startScreen')
    await user.click(await screen.findByRole('button', { name: 'Scan now' }))
    await waitFor(() => expect(start).toHaveBeenCalledOnce())
    expect(await screen.findByRole('button', { name: 'Scan now' })).toBeEnabled()
  })
  it('explains when there is no screen yet, and when one is running', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: true, error: null, screen: null })
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByText(/No scan yet/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Scanning…' })).toBeDisabled()
  })
  it('shows why a screen failed', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: false, error: 'The screen failed.', screen: null })
    const user = await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByRole('alert')).toHaveTextContent('The screen failed.')
    vi.spyOn(api, 'startScreen').mockRejectedValue(new ApiError('The server did not answer.', 'network'))
    await user.click(screen.getByRole('button', { name: 'Scan now' }))
    await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('The server did not answer.'))
  })
})

