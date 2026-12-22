import { describe, expect, it } from 'vitest'
import { MOCK_AGENT } from '../api/mock/data'
import type { AgentClosedTrade, AgentSnapshot } from '../api/types'
import { answer, bands, decisionName, exitName, exits, partLessons, signedRupees, structureName } from './agent'

const closed = MOCK_AGENT.closed!
const trade = (net: string, conviction: number | null, reasons = ['stop_loss']): AgentClosedTrade => ({ ...closed[0]!, net, conviction, reasons })

describe('labels', () => {
  it('names structures, decisions and exits, and leaves unknown ones as they are', () => {
    expect(structureName('iron_condor')).toBe('Iron condor')
    expect(structureName('strangle')).toBe('strangle')
    expect(decisionName('blocked')).toBe('Blocked by a rule')
    expect(decisionName('other')).toBe('other')
    expect(exitName('loss_limit_hit')).toBe('Loss limit hit')
    expect(exitName('time exit: last daily run')).toBe('time exit: last daily run')
    expect(signedRupees(-180.4)).toBe('−₹180')
    expect(signedRupees(0)).toBe('+₹0')
  })
})

describe('learning tables', () => {
  it('groups closed trades by conviction band, skipping those without one', () => {
    const found = bands([...closed, trade('-50.00', null)])
    expect(found.map((b) => b.label)).toEqual(['50–59', '60–69', '70+'])
    expect(found.map((b) => [b.trades, b.wins])).toEqual([[1, 0], [1, 1], [1, 1]])
    expect(found[0]!.net).toBeCloseTo(-180.4)
  })
  it('counts exits by their first reason, most common first', () => {
    const found = exits([...closed, trade('10.00', 60, [])])
    expect(found[0]).toEqual({ reason: 'profit_target', trades: 2, net: 490.6 })
    expect(found.map((e) => e.reason)).toEqual(['profit_target', 'stop_loss', 'unknown'])
  })
  it('compares each part of the score in wins and losses, using only matching choices', () => {
    const lessons = partLessons(closed, MOCK_AGENT.decisions!)
    const delta = lessons.find((l) => l.name === 'Delta')!
    expect(delta.wins).toBeCloseTo((8.4 * 0.9) / 15)
    expect(delta.losses).toBeCloseTo((8.4 * 0.5) / 15)
    const onlyWins = partLessons([closed[0]!], MOCK_AGENT.decisions!)
    expect(onlyWins[0]!.losses).toBeNull()
    const other = { ...closed[0]!, label: 'something else' }
    expect(partLessons([other], MOCK_AGENT.decisions!)).toEqual([])
  })
})

describe('answers without a language model', () => {
  const ask = (q: string, s: AgentSnapshot = MOCK_AGENT) => answer(q, s)
  it('answers each topic from the snapshot', () => {
    expect(ask('How is it doing?')).toMatch(/^Since 7 Dec 2026: \+₹412 on ₹5,00,000 paper capital .* 3 closed trades, 2 won\. Risk next to it: worst week −₹180/)
    expect(ask('Why no trade today?')).toBe('11 Dec 2026: Opened. chose conviction 70, profit at target ₹59.')
    expect(ask('What is open?')).toMatch(/^1 open: Bull put spread 24800 sold, 24700 bought, expiry 22 Dec 2026: \+₹102 now, can lose at most ₹5,649\.$/)
    expect(ask('What does the market say?')).toBe('On 11 Dec 2026 for the 22 Dec 2026 expiry: Nifty forward 25412, ATM IV 14.1%, expected move ±2.4%; biggest put OI at 25000, biggest call OI at 26000, put/call OI ratio 0.94.')
    expect(ask('What was the worst trade?')).toMatch(/^Iron condor .* −₹180 after ₹402 costs, closed by Stop loss\.$/)
    expect(ask('Is the kill switch on?')).toMatch(/^The kill switch is off/)
    expect(ask('kill switch', { ...MOCK_AGENT, killSwitch: true })).toMatch(/^The kill switch is on/)
    expect(ask('When does it run?')).toMatch(/19:15, 21:15 and 23:15 IST/)
    expect(ask('tell me a joke')).toMatch(/^I can answer/)
  })
  it('handles empty parts of the snapshot', () => {
    const empty: AgentSnapshot = { ...MOCK_AGENT, decisions: [], open: [], closed: [], market: null }
    expect(ask('why today', empty)).toBe('No decision yet.')
    expect(ask('what is open', empty)).toBe('Nothing is open.')
    expect(ask('market', empty)).toBe('No market reading yet.')
    expect(ask('worst', empty)).toBe('No closed trades yet.')
    const bare: AgentSnapshot = { ...MOCK_AGENT, decisions: undefined, open: undefined, closed: undefined }
    expect(ask('why', bare)).toBe('No decision yet.')
    expect(ask('open', bare)).toBe('Nothing is open.')
    expect(ask('worst', bare)).toBe('No closed trades yet.')
    const blocked = { ...MOCK_AGENT, decisions: [{ ...MOCK_AGENT.decisions![1]!, reason: '' }] }
    expect(ask('why', blocked)).toMatch(/^10 Dec 2026: Blocked by a rule\. max_loss_exceeds_budget.*\. The rule check said: max_loss/)
    const oneSided = { ...MOCK_AGENT, market: { ...MOCK_AGENT.market!, callWall: null, putCallRatio: null } }
    expect(ask('market', oneSided)).toMatch(/biggest put OI at 25000\.$/)
  })
  it('says when it has not started', () => {
    expect(answer('how', { status: 'waiting', killSwitch: false, startDay: '2026-12-07' })).toBe('The agent has no trading day yet. Its first trading day is 7 Dec 2026. It runs at 19:15, 21:15 and 23:15 IST on weekdays.')
    expect(answer('how', { status: 'starting', killSwitch: false })).toBe('The agent has no trading day yet. It runs at 19:15, 21:15 and 23:15 IST on weekdays.')
  })
})
