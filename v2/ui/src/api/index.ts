import type { Api } from './types'
import { LIVE_MODE, MOCK_DELAY_MS } from '../constants'
import { liveAgent, liveCharts, liveScreen } from './http'
import { createMockApi, type MockOptions } from './mock/mockApi'

/** Tests use a fixed clock and no delay; the running app stamps scans with the real time. */
export const mockOptions = (test: boolean): MockOptions => (test ? { delayMs: 0 } : { delayMs: MOCK_DELAY_MS, now: () => new Date() })

/** In live mode the server answers everything except sign-in, which is still the demo account. */
export const composeApi = (mock: Api, live: boolean): Api => (live ? { ...mock, ...liveScreen, ...liveAgent, ...liveCharts } : mock)

export const LIVE = import.meta.env.VITE_API_MODE === LIVE_MODE
const make = (): Api => composeApi(createMockApi(mockOptions(import.meta.env.MODE === 'test')), LIVE)

// The interface talks to this object only.
export let api: Api = make()

/** Tests call this to start each case from the sample state. */
export function resetMockApi(): void {
  api = make()
}
