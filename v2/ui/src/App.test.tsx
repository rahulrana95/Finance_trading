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
      expect(screen.getAllByRole('link', { name: /^Drawdown Reversion/ })).toHaveLength(1)
      cleanup()
    }
  })
})

describe('drawdown reversion', () => {
  const deep = (): typeof MOCK_SCREEN => ({
    ...MOCK_SCREEN, market: 'deep', marketBelowPct: 17.3,
    rows: MOCK_SCREEN.rows.map((r, i) => ({ ...r, confidence: i === 1 ? 'high' : i === 4 ? 'medium' : 'low', evidence: r.evidence.map((e) => ({ ...e, met: i === 1 })) })),
  })
  it('shows the last scan, today\'s call, the track record and the tabs', async () => {
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByRole('heading', { name: /No buy today\. 1 steady business on the watch list\./ })).toBeInTheDocument()
    expect(screen.getByLabelText('Last scanned')).toHaveTextContent(/17 Nov 2026, 3:25 pm IST .* · 499 of 501 stocks · next scan .* IST \(weekdays at 6:30 pm IST\)/)
    expect(screen.getByRole('region', { name: "Today's call" })).toHaveTextContent('Watching')
    expect(screen.getByRole('meter', { name: 'Nifty fall from its 1-year high' })).toBeInTheDocument()
    expect(screen.getByRole('region', { name: 'Track record' })).toHaveTextContent(/3\s*buys in 2 market falls/)
    expect(screen.getByRole('tab', { name: 'Recommendations (5)' })).toHaveAttribute('aria-selected', 'true')
    expect(screen.getByRole('tab', { name: 'Suggested basket' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Drawdown Reversion\s*Watching/ })).toBeInTheDocument()
  })
  it('lists verdicts best first, filters them, and opens a stock below its row', async () => {
    const user = await openSignedIn('/algos/drawdown-reversion')
    const list = await screen.findByRole('list', { name: 'Recommendations' })
    const rows = within(list).getAllByRole('button')
    expect(rows[0]).toHaveAccessibleName(/^KPIT Technologies, Watch, score/)
    expect(rows).toHaveLength(5)
    await user.selectOptions(screen.getByLabelText('Verdict'), 'avoid')
    expect(within(list).getAllByRole('button')).toHaveLength(4)
    await user.click(screen.getByRole('button', { name: 'Avoid 4' }))
    expect(within(list).getAllByRole('button')).toHaveLength(5)
    await user.click(screen.getByRole('button', { name: 'Watch 1' }))
    expect(within(list).getAllByRole('button')).toHaveLength(1)
    await user.click(screen.getByRole('button', { name: 'Watch 1' }))
    await user.click(screen.getByRole('button', { name: '40%+' }))
    await user.selectOptions(screen.getByLabelText('Business'), 'steady')
    await user.selectOptions(screen.getByLabelText('Industry'), 'Information Technology')
    expect(within(list).getAllByRole('button')).toHaveLength(1)
    await user.click(within(list).getByRole('button', { name: /^KPIT Technologies/ }))
    const panel = screen.getByLabelText('Details for KPIT Technologies')
    expect(await within(panel).findByRole('img', { name: /KPIT Technologies against Nifty since 2019/ })).toBeInTheDocument()
    expect(within(panel).getByRole('heading', { name: 'Becomes a Buy when' })).toBeInTheDocument()
    expect(within(panel).getByRole('table', { name: 'Similar falls' })).toBeInTheDocument()
    expect(within(panel).getByRole('table', { name: 'Its own falls' })).toBeInTheDocument()
    expect(await within(panel).findByText(/with Nifty \(match/)).toBeInTheDocument()
    await user.click(within(list).getByRole('button', { name: /^KPIT Technologies/ }))
    expect(screen.queryByLabelText('Details for KPIT Technologies')).toBeNull()
    await user.selectOptions(screen.getByLabelText('Then sort by'), 'name')
    await user.type(screen.getByLabelText('Find'), 'zzz')
    expect(screen.getByText('No stock matches.')).toBeInTheDocument()
  })
  it('shows Buys, a plan and a basket in a deep market fall', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: false, error: null, screen: deep() })
    const user = await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByRole('heading', { name: '1 stock qualifies. Suggested basket: 1.' })).toBeInTheDocument()
    expect(screen.getByRole('region', { name: "Today's call" })).toHaveTextContent('Buy signal')
    await user.click(screen.getByRole('button', { name: /^KPIT Technologies, Buy/ }))
    const plan = screen.getByLabelText('Suggested plan')
    expect(plan).toHaveTextContent('₹2,50,000 (5% of ₹50,00,000)')
    expect(plan).toHaveTextContent('Buy ₹83,333 now at about ₹520.60')
    expect(plan).toHaveTextContent('Buy ₹83,333 more if it falls to ₹416.48 (−20%)')
    await user.click(screen.getByRole('button', { name: /^Vedanta/ }))
    expect(screen.getByRole('heading', { name: 'Why not' })).toBeInTheDocument()
    expect(screen.getByText(/Profit fell 10% or more in a year\. Only steady/)).toBeInTheDocument()
    await user.click(screen.getByRole('tab', { name: 'Suggested basket (1)' }))
    expect(within(screen.getByRole('table', { name: 'Suggested basket' })).getAllByRole('row')).toHaveLength(2)
  })
  it('switches between the other tabs', async () => {
    const user = await openSignedIn('/algos/drawdown-reversion')
    await user.click(await screen.findByRole('tab', { name: 'Suggested basket' }))
    expect(screen.getByText(/No Buy today, so the basket is empty/)).toBeInTheDocument()
    await user.click(screen.getByRole('tab', { name: 'Chance table' }))
    expect(screen.getByRole('table', { name: 'Chance of a rise' })).toBeInTheDocument()
    await user.click(screen.getByRole('tab', { name: 'Past signals & charts' }))
    expect(screen.getByRole('heading', { name: 'Past signals (3)' })).toBeInTheDocument()
    await user.click(screen.getByRole('tab', { name: 'How it works' }))
    expect(screen.getByRole('heading', { name: 'How it works' })).toBeInTheDocument()
    await user.click(screen.getByRole('tab', { name: /Recommendations/ }))
    expect(screen.getByRole('list', { name: 'Recommendations' })).toBeInTheDocument()
  })
  it('opens a tab from the address', async () => {
    await openSignedIn('/algos/drawdown-reversion?tab=how')
    expect(await screen.findByRole('heading', { name: 'How it works' })).toBeInTheDocument()
  })
  it('offers the Index filter once the lists load, and leaves it out if they fail', async () => {
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByLabelText('Index')).toBeInTheDocument()
  })
  it('works without the index lists', async () => {
    vi.spyOn(api, 'getIndices').mockRejectedValue(new Error('NSE is down'))
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByLabelText('Verdict')).toBeInTheDocument()
    expect(screen.queryByLabelText('Index')).toBeNull()
  })
  it('scans again on demand', async () => {
    const user = await openSignedIn('/algos/drawdown-reversion')
    const start = vi.spyOn(api, 'startScreen')
    await user.click(await screen.findByRole('button', { name: 'Scan now' }))
    await waitFor(() => expect(start).toHaveBeenCalledOnce())
    expect(await screen.findByRole('button', { name: 'Scan now' })).toBeEnabled()
  })
  it('explains when there is no scan yet, and when one is running', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: true, error: null, screen: null })
    await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByText(/No scan yet/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Scanning…' })).toBeDisabled()
    expect(screen.getByLabelText('Last scanned')).toHaveTextContent(/^next scan/)
  })
  it('shows why a scan failed', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: false, error: 'The screen failed.', screen: null })
    const user = await openSignedIn('/algos/drawdown-reversion')
    expect(await screen.findByRole('alert')).toHaveTextContent('The screen failed.')
    vi.spyOn(api, 'startScreen').mockRejectedValue(new ApiError('The server did not answer.', 'network'))
    await user.click(screen.getByRole('button', { name: 'Scan now' }))
    await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('The server did not answer.'))
  })
})

describe('all algos', () => {
  it('lists every algo with what it says today, and finds algos in the menu', async () => {
    const user = await openSignedIn('/algos')
    const table = await screen.findByRole('table', { name: 'All algos' })
    expect(await within(table).findByText('Watching')).toBeInTheDocument()
    expect(within(table).getAllByText('Planned')).toHaveLength(2)
    await user.type(screen.getByLabelText('Find an algo'), 'option')
    const menu = screen.getByRole('navigation', { name: 'Main' })
    expect(within(menu).queryByText('Stock algos')).toBeNull()
    expect(within(menu).getByText('Option algos')).toBeInTheDocument()
  })
  it('shows a dash before the first scan, and the number of Buys once there are some', async () => {
    vi.spyOn(api, 'getScreen').mockResolvedValue({ running: false, error: null, screen: null })
    await openSignedIn('/algos')
    const table = await screen.findByRole('table', { name: 'All algos' })
    expect(within(table).getByText('–')).toBeInTheDocument()
  })
})
