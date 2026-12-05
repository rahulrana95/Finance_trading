import { describe, expect, it } from 'vitest'
import { DEMO_EMAIL, DEMO_PASSWORD, MOCK_BAR_COUNT, MOCK_SCREEN } from './data'
import { createMockApi } from './mockApi'

describe('mock sign-in', () => {
  it('accepts the demo account, ignoring case and spaces in the email', async () => {
    const api = createMockApi({ delayMs: 0 })
    expect(await api.signIn(` ${DEMO_EMAIL.toUpperCase()} `, DEMO_PASSWORD)).toEqual({ email: DEMO_EMAIL })
  })
  it('refuses wrong details, and locks after five tries', async () => {
    const api = createMockApi({ delayMs: 0 })
    for (let i = 0; i < 5; i++) await expect(api.signIn(DEMO_EMAIL, 'wrong')).rejects.toMatchObject({ code: 'invalid_credentials' })
    await expect(api.signIn(DEMO_EMAIL, DEMO_PASSWORD)).rejects.toMatchObject({ code: 'locked' })
  })
  it('resets the count after a good sign-in', async () => {
    const api = createMockApi({ delayMs: 0 })
    for (let i = 0; i < 4; i++) await expect(api.signIn(DEMO_EMAIL, 'wrong')).rejects.toBeTruthy()
    await api.signIn(DEMO_EMAIL, DEMO_PASSWORD)
    await expect(api.signIn(DEMO_EMAIL, 'wrong')).rejects.toMatchObject({ code: 'invalid_credentials' })
  })
})

describe('mock scans', () => {
  it('gives the sample scan, and a fresh one stamped with the clock on demand', async () => {
    const api = createMockApi({ delayMs: 0, now: () => new Date('2026-12-05T10:00:00Z') })
    expect((await api.getScreen()).screen).toEqual(MOCK_SCREEN)
    const fresh = await api.startScreen()
    expect(fresh).toMatchObject({ running: false, error: null })
    expect(fresh.screen?.createdAt).toBe('2026-12-05T10:00:00.000Z')
    expect((await api.getScreen()).screen?.id).toBe('scan-1')
  })
  it('answers after a short pause when asked to', async () => {
    const api = createMockApi({ delayMs: 1 })
    expect((await api.getScreen()).running).toBe(false)
  })
  it('hands out copies, so callers cannot change the sample', async () => {
    const api = createMockApi({ delayMs: 0 })
    const first = await api.getScreen()
    first.screen!.rows.length = 0
    expect((await api.getScreen()).screen?.rows.length).toBe(MOCK_SCREEN.rows.length)
  })
})

describe('mock prices for charts', () => {
  it('gives the sample market path, cut to dates when asked, and refuses unknown stocks', async () => {
    const api = createMockApi({ delayMs: 0 })
    expect(await api.getPrices('^NSEI')).toHaveLength(160)
    const cut = await api.getPrices('TITAN', '2020-01-01', '2020-01-31')
    expect(cut.map((p) => p.day)).toEqual(['2020-01-06', '2020-01-13', '2020-01-20', '2020-01-27'])
    await expect(api.getPrices('ZZZ')).rejects.toMatchObject({ code: 'not_found' })
  })
})

describe('mock charts and recordings', () => {
  const body = { indicators: [], columns: ['time'], periods: [{ start: 1, end: 2, rows: [[1], [2]] }] }
  it('serves symbols and steady candles, and refuses unknown symbols', async () => {
    const api = createMockApi({ delayMs: 0 })
    expect((await api.getSymbols()).map((s) => s.symbol)).toContain('^NSEI')
    const a = await api.getCandles('RELIANCE.NS', '5m')
    expect(a.candles).toHaveLength(MOCK_BAR_COUNT)
    expect(a.candles[1]!.t - a.candles[0]!.t).toBe(300_000)
    expect((await api.getCandles('^NSEI', 'weird')).candles[0]!.c).toBeGreaterThan(20_000)
    await expect(api.getCandles('NOPE', '1d')).rejects.toMatchObject({ code: '404' })
  })
  it('saves, lists, reads and deletes recordings', async () => {
    const api = createMockApi({ delayMs: 0 })
    const saved = await api.saveSnapshot({ name: 'x', symbol: '^NSEI', interval: '1d', note: '', body })
    expect(saved).toMatchObject({ id: 1, periods: 1, bars: 2 })
    expect(saved).not.toHaveProperty('body')
    expect(await api.listSnapshots()).toHaveLength(1)
    expect((await api.getSnapshot(1)).body).toEqual(body)
    await api.deleteSnapshot(1)
    expect(await api.listSnapshots()).toEqual([])
    await expect(api.getSnapshot(1)).rejects.toMatchObject({ code: '404' })
    await expect(api.deleteSnapshot(1)).rejects.toMatchObject({ code: '404' })
  })
})
