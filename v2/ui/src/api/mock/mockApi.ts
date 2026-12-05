// Sample answers so the interface works without the server (local development and tests).
import { ApiError, type Api, type Session } from '../types'
import { MOCK_DELAY_MS } from '../../constants'
import { DEMO_EMAIL, DEMO_PASSWORD, MOCK_MARKET, MOCK_NOW, MOCK_SCREEN } from './data'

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
      if (!MOCK_SCREEN.signals.some((x) => x.symbol === symbol) && symbol !== '^NSEI') throw new ApiError(`Unknown stock ${symbol}`, 'not_found')
      return wait(MOCK_MARKET.map((p) => ({ day: p.day, close: p.close / 10 })).filter((p) => (!start || p.day >= start) && (!end || p.day <= end)))
    },
  }
}
