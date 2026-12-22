import { AGENT_URL, CANDLES_URL, DEFAULT_ERROR, SNAPSHOTS_URL, SYMBOLS_URL, INDICES_URL, OWNER_HEADER, POLL_MS, PRICES_URL, SCREEN_POLL_TRIES, SCAN_URL } from '../constants'
import { sleep as realSleep, type Sleep } from '../lib/sleep'
import { ApiError, type AgentSnapshot, type Api, type Candles, type ChartSymbol, type DayClose, type IndexList, type ScreenState, type Snapshot, type SnapshotSummary } from './types'

/** Send a request and read the JSON answer; failures become ApiError with the server's reason. */
async function request<T>(url: string, init: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(url, { ...init, headers: { Accept: 'application/json', ...init.headers } })
  } catch {
    throw new ApiError('The server did not answer. Check your connection and try again.', 'network')
  }
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as { detail?: unknown } | null
    throw new ApiError(typeof body?.detail === 'string' ? body.detail : DEFAULT_ERROR, String(response.status))
  }
  return (response.status === 204 ? undefined : await response.json()) as T
}

export const getJson = <T>(url: string): Promise<T> => request<T>(url, {})

export const postJson = <T>(url: string, body: unknown, headers: Record<string, string> = {}): Promise<T> =>
  request<T>(url, { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(body) })

/** The server finishes work in the background, so ask again until it is done or tries run out. */
export async function waitUntil<T>(get: () => Promise<T>, done: (value: T) => boolean, sleep: Sleep = realSleep, tries: number = SCREEN_POLL_TRIES): Promise<T> {
  let value = await get()
  for (let i = 1; i < tries && !done(value); i++) {
    await sleep(POLL_MS)
    value = await get()
  }
  return value
}

const latestScreen = (): Promise<ScreenState> => getJson<ScreenState>(`${SCAN_URL}/latest`)

/** Only the dates that are set are sent. */
export function datesQuery(start?: string, end?: string): string {
  const params = new URLSearchParams()
  if (start) params.set('start', start)
  if (end) params.set('end', end)
  const query = params.toString()
  return query ? `?${query}` : ''
}

export const liveScreen: Pick<Api, 'getScreen' | 'startScreen' | 'getPrices' | 'getIndices'> = {
  getIndices: () => getJson<IndexList[]>(INDICES_URL),
  getScreen: latestScreen,
  getPrices: (symbol, start, end) => getJson<DayClose[]>(`${PRICES_URL}/${encodeURIComponent(symbol)}${datesQuery(start, end)}`),
  startScreen: async () => {
    const started = await postJson<ScreenState>(SCAN_URL, {})
    return started.running ? waitUntil(latestScreen, (state) => !state.running) : started
  },
}

export const liveAgent: Pick<Api, 'getAgent' | 'setKillSwitch'> = {
  getAgent: () => getJson<AgentSnapshot>(AGENT_URL),
  setKillSwitch: (on, ownerToken) => postJson<{ on: boolean }>(`${AGENT_URL}/kill-switch`, { on }, ownerToken ? { [OWNER_HEADER]: ownerToken } : {}),
}

export const liveCharts: Pick<Api, 'getSymbols' | 'getCandles' | 'listSnapshots' | 'getSnapshot' | 'saveSnapshot' | 'deleteSnapshot'> = {
  getSymbols: () => getJson<ChartSymbol[]>(SYMBOLS_URL),
  getCandles: (symbol, interval) => getJson<Candles>(`${CANDLES_URL}/${encodeURIComponent(symbol)}?interval=${encodeURIComponent(interval)}`),
  listSnapshots: () => getJson<SnapshotSummary[]>(SNAPSHOTS_URL),
  getSnapshot: (id) => getJson<Snapshot>(`${SNAPSHOTS_URL}/${id}`),
  saveSnapshot: (snapshot) => postJson<SnapshotSummary>(SNAPSHOTS_URL, snapshot),
  deleteSnapshot: (id) => request<void>(`${SNAPSHOTS_URL}/${id}`, { method: 'DELETE' }),
}
