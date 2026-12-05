import { describe, expect, it } from 'vitest'
import { composeApi, mockOptions } from './index'
import { liveCharts, liveScreen } from './http'
import { createMockApi } from './mock/mockApi'

describe('composeApi', () => {
  const mock = createMockApi({ delayMs: 0 })
  it('keeps the mock untouched when not live', () => expect(composeApi(mock, false)).toBe(mock))
  it('uses the server for scans and prices, and keeps the demo sign-in', () => {
    const api = composeApi(mock, true)
    expect(api.getScreen).toBe(liveScreen.getScreen)
    expect(api.startScreen).toBe(liveScreen.startScreen)
    expect(api.getIndices).toBe(liveScreen.getIndices)
    expect(api.getPrices).toBe(liveScreen.getPrices)
    expect(api.getCandles).toBe(liveCharts.getCandles)
    expect(api.signIn).toBe(mock.signIn)
  })
})

describe('mock options', () => {
  it('uses no delay and the fixed clock in tests', () => expect(mockOptions(true)).toEqual({ delayMs: 0 }))
  it('uses a short delay and the real clock when running', () => {
    const options = mockOptions(false)
    expect(options.delayMs).toBe(150)
    expect(Math.abs(options.now!().getTime() - Date.now())).toBeLessThan(1000)
  })
})
