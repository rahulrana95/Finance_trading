// Sample answers so the interface works without the server (local development and tests).
import { ApiError, type Api, type Session, type Snapshot } from '../types'
import { MOCK_DELAY_MS } from '../../constants'
import { DEMO_EMAIL, DEMO_PASSWORD, MOCK_AGENT, MOCK_DAILY_NIFTY, MOCK_DAILY_STOCK, MOCK_INDICES, MOCK_NOW, MOCK_OWNER_TOKEN, MOCK_SCREEN, MOCK_SYMBOLS, mockBars } from './data'

const clone = <T>(x: T): T => structuredClone(x)
const MAX_SIGN_IN_TRIES = 5

export interface MockOptions {
  delayMs?: number
  now?: () => Date
}

export function createMockApi({ delayMs = MOCK_DELAY_MS, now = () => new Date(MOCK_NOW) }: MockOptions = {}): Api {
  const wait = <T>(value: T): Promise<T> =>
    new Promise((resolve) => (delayMs ? setTimeout(() => resolve(clone(value)), delayMs) : resolve(clone(value))))
  let screen = clone(MOCK_SCREEN)
  let failedSignIns = 0
  let scans = 0
  let killSwitch = MOCK_AGENT.killSwitch
  let snapshots: Snapshot[] = []
  let nextId = 1
  const summary = ({ body, ...rest }: Snapshot) => ({ ...rest, periods: body.periods.length, bars: body.periods.reduce((n, p) => n + p.rows.length, 0) })
  const find = (id: number): Snapshot => {
    const found = snapshots.find((s) => s.id === id)
    if (!found) throw new ApiError('No such recording', '404')
    return found
  }

  return {
    async signIn(email, password): Promise<Session> {
      if (failedSignIns >= MAX_SIGN_IN_TRIES) throw new ApiError('Too many attempts. Try again in 15 minutes.', 'locked')
      if (email.trim().toLowerCase() !== DEMO_EMAIL || password !== DEMO_PASSWORD) {
        failedSignIns += 1
        throw new ApiError('Email or password is not right.', 'invalid_credentials')
      }
      failedSignIns = 0
      return wait({ email: DEMO_EMAIL })
    },
    getScreen: () => wait({ running: false, error: null, screen }),
    async startScreen() {
      scans += 1
      screen = { ...screen, id: `scan-${scans}`, createdAt: now().toISOString() }
      return wait({ running: false, error: null, screen })
    },
    async getPrices(symbol, start, end) {
      const known = symbol === '^NSEI' || [...MOCK_SCREEN.signals, ...MOCK_SCREEN.rows].some((x) => x.symbol === symbol)
      if (!known) throw new ApiError(`Unknown stock ${symbol}`, 'not_found')
      const closes = symbol === '^NSEI' ? MOCK_DAILY_NIFTY : MOCK_DAILY_STOCK
      return wait(closes.filter((p) => (!start || p.day >= start) && (!end || p.day <= end)))
    },
    getIndices: () => wait(MOCK_INDICES),
    getAgent: () => wait({ ...MOCK_AGENT, killSwitch }),
    async setKillSwitch(on, ownerToken) {
      if (!on && ownerToken !== MOCK_OWNER_TOKEN) throw new ApiError('Only the owner can turn the kill switch off', '403')
      killSwitch = on
      return wait({ on })
    },
    getSymbols: () => wait(MOCK_SYMBOLS),
    async getCandles(symbol, interval) {
      if (!MOCK_SYMBOLS.some((s) => s.symbol === symbol)) throw new ApiError(`Unknown symbol ${symbol}`, '404')
      return wait({ symbol, interval, source: 'Sample data', live: false, candles: mockBars(symbol, interval) })
    },
    listSnapshots: () => wait(snapshots.map(summary)),
    getSnapshot: async (id) => wait(find(id)),
    async saveSnapshot(input) {
      const draft: Snapshot = { ...input, id: nextId++, createdAt: now().toISOString(), periods: 0, bars: 0 }
      const saved = { ...draft, ...summary(draft) }
      snapshots = [saved, ...snapshots]
      return wait(summary(saved))
    },
    async deleteSnapshot(id) {
      find(id)
      snapshots = snapshots.filter((s) => s.id !== id)
      return wait(undefined)
    },
  }
}
