// Sample answers so the interface works without the server (local development and tests).
import { ApiError, type Api, type Session } from '../types'
import { MOCK_DELAY_MS } from '../../constants'
import { DEMO_EMAIL, DEMO_PASSWORD, MOCK_AGENT, MOCK_DAILY_NIFTY, MOCK_DAILY_STOCK, MOCK_INDICES, MOCK_NOW, MOCK_OWNER_TOKEN, MOCK_SCREEN } from './data'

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
  }
}
