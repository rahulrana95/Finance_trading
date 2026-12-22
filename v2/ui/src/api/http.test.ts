import { afterEach, describe, expect, it, vi } from 'vitest'
import { datesQuery, getJson, liveScreen, postJson, waitUntil } from './http'
import { sleep } from '../lib/sleep'

const reply = (ok: boolean, status: number, body: unknown) =>
  vi.fn().mockResolvedValue({ ok, status, json: () => (body === undefined ? Promise.reject(new Error('no json')) : Promise.resolve(body)) })

afterEach(() => vi.unstubAllGlobals())

describe('getJson', () => {
  it('returns the document', async () => {
    vi.stubGlobal('fetch', reply(true, 200, { a: 1 }))
    expect(await getJson('/x')).toEqual({ a: 1 })
  })
  it("uses the server's reason for a failure", async () => {
    vi.stubGlobal('fetch', reply(false, 404, { detail: 'Unknown stock NOPE' }))
    await expect(getJson('/x')).rejects.toMatchObject({ message: 'Unknown stock NOPE', code: '404' })
  })
  it('falls back to a general message when the failure has no readable reason', async () => {
    for (const body of [{ detail: [{ msg: 'bad' }] }, undefined]) {
      vi.stubGlobal('fetch', reply(false, 500, body))
      await expect(getJson('/x')).rejects.toMatchObject({ message: 'Something went wrong.', code: '500' })
    }
  })
  it('says so when the server cannot be reached', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('offline')))
    await expect(getJson('/x')).rejects.toMatchObject({ code: 'network' })
  })
})

describe('postJson', () => {
  it('sends the body as JSON', async () => {
    const fetchMock = reply(true, 202, { id: 'r1' })
    vi.stubGlobal('fetch', fetchMock)
    expect(await postJson('/x', { kind: 'dry_run' })).toEqual({ id: 'r1' })
    expect(fetchMock.mock.calls[0]![1]).toMatchObject({ method: 'POST', body: '{"kind":"dry_run"}', headers: { Accept: 'application/json', 'Content-Type': 'application/json' } })
  })
})

describe('sleep', () => {
  it('waits and then continues', async () => {
    await expect(sleep(1)).resolves.toBeUndefined()
  })
})

describe('live screener', () => {
  const state = (running: boolean) => ({ running, error: null, screen: null })
  it('reads the latest screen', async () => {
    const fetchMock = reply(true, 200, state(false))
    vi.stubGlobal('fetch', fetchMock)
    expect(await liveScreen.getScreen()).toEqual(state(false))
    expect(fetchMock.mock.calls[0]![0]).toBe('/api/algos/drawdown-reversion/latest')
  })
  it('starts a screen and waits until it is no longer running', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: true, status: 202, json: () => Promise.resolve(state(true)) })
      .mockResolvedValue({ ok: true, status: 200, json: () => Promise.resolve(state(false)) })
    vi.stubGlobal('fetch', fetchMock)
    expect((await liveScreen.startScreen()).running).toBe(false)
    expect(fetchMock.mock.calls.map((c) => c[0])).toEqual(['/api/algos/drawdown-reversion', '/api/algos/drawdown-reversion/latest'])
  })
  it('does not wait when the screen was not started', async () => {
    const fetchMock = reply(true, 202, state(false))
    vi.stubGlobal('fetch', fetchMock)
    await liveScreen.startScreen()
    expect(fetchMock).toHaveBeenCalledOnce()
  })
})

describe('waitUntil', () => {
  it('uses the real pause and the default number of tries when none are given', async () => {
    const get = vi.fn().mockResolvedValue(1)
    expect(await waitUntil(get, () => true)).toBe(1)
    expect(get).toHaveBeenCalledOnce()
  })
})

describe('prices for charts', () => {
  it('sends only the dates that are set', () => {
    expect(datesQuery()).toBe('')
    expect(datesQuery('2020-01-01')).toBe('?start=2020-01-01')
    expect(datesQuery(undefined, '2020-02-01')).toBe('?end=2020-02-01')
    expect(datesQuery('2020-01-01', '2020-02-01')).toBe('?start=2020-01-01&end=2020-02-01')
  })
  it('asks the server for a stock between two dates', async () => {
    const fetchMock = reply(true, 200, [])
    vi.stubGlobal('fetch', fetchMock)
    await liveScreen.getPrices('M&M', '2020-01-01', '2020-02-01')
    expect(fetchMock.mock.calls[0]![0]).toBe('/api/prices/M%26M?start=2020-01-01&end=2020-02-01')
  })
  it('asks the server for the NSE index lists', async () => {
    const fetchMock = reply(true, 200, [])
    vi.stubGlobal('fetch', fetchMock)
    expect(await liveScreen.getIndices()).toEqual([])
    expect(fetchMock.mock.calls[0]![0]).toBe('/api/indices')
  })
})

describe('waitUntil with a pause', () => {
  it('asks again until done, pausing between tries, and gives up after the allowed tries', async () => {
    const get = vi.fn().mockResolvedValueOnce(1).mockResolvedValueOnce(2).mockResolvedValue(3)
    const pause = vi.fn().mockResolvedValue(undefined)
    expect(await waitUntil(get, (v) => v === 3, pause)).toBe(3)
    expect(pause.mock.calls).toEqual([[1000], [1000]])
    const never = vi.fn().mockResolvedValue(0)
    expect(await waitUntil(never, () => false, () => Promise.resolve(), 3)).toBe(0)
    expect(never).toHaveBeenCalledTimes(3)
  })
})

describe('liveAgent', () => {
  it('reads the snapshot and sends the kill switch, with the owner token only when given', async () => {
    const { liveAgent } = await import('./http')
    const fetchMock = reply(true, 200, { status: 'waiting', killSwitch: false })
    vi.stubGlobal('fetch', fetchMock)
    expect(await liveAgent.getAgent()).toEqual({ status: 'waiting', killSwitch: false })
    expect(fetchMock.mock.calls[0]![0]).toBe('/api/agent')
    await liveAgent.setKillSwitch(true)
    expect(fetchMock.mock.calls[1]![0]).toBe('/api/agent/kill-switch')
    expect(fetchMock.mock.calls[1]![1].headers).not.toHaveProperty('X-Steady-Admin')
    expect(fetchMock.mock.calls[1]![1].body).toBe('{"on":true}')
    await liveAgent.setKillSwitch(false, 'secret')
    expect(fetchMock.mock.calls[2]![1].headers['X-Steady-Admin']).toBe('secret')
  })
})

describe('liveCharts', () => {
  it('asks the server for symbols, candles and recordings', async () => {
    const { liveCharts } = await import('./http')
    const fetchMock = reply(true, 200, [])
    vi.stubGlobal('fetch', fetchMock)
    await liveCharts.getSymbols()
    await liveCharts.getCandles('^NSEI', '5m')
    await liveCharts.listSnapshots()
    await liveCharts.getSnapshot(3)
    await liveCharts.saveSnapshot({ name: 'a', symbol: '^NSEI', interval: '1d', note: '', body: { indicators: [], columns: [], periods: [] } })
    expect(fetchMock.mock.calls.map((c) => c[0])).toEqual(['/api/symbols', '/api/candles/%5ENSEI?interval=5m', '/api/snapshots', '/api/snapshots/3', '/api/snapshots'])
  })
  it('deletes a recording; the server answers with no body', async () => {
    const { liveCharts } = await import('./http')
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 204, json: () => Promise.reject(new Error('no body')) })
    vi.stubGlobal('fetch', fetchMock)
    expect(await liveCharts.deleteSnapshot(4)).toBeUndefined()
    expect(fetchMock.mock.calls[0]).toMatchObject(['/api/snapshots/4', { method: 'DELETE' }])
  })
})
