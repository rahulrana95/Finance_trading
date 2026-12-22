import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { MOCK_AGENT } from '../../api/mock/data'
import type { AgentSnapshot } from '../../api/types'
import { ClosedTable, EquityLine, Limit, MarketCard, OpenTrade, Overview, Parts } from './Overview'
import { DataHealth, DecisionItem, Learning } from './Tabs'

const open = MOCK_AGENT.open![0]!
const account = MOCK_AGENT.account!

describe('overview pieces at their edges', () => {
  it('fills a limit meter, turns it red near the limit, and copes with a zero limit', () => {
    const { container } = render(
      <>
        <Limit label="a" used={10} limit={100} />
        <Limit label="b" used={90} limit={100} />
        <Limit label="c" used={5} limit={0} />
      </>,
    )
    const fills = [...container.querySelectorAll('.meter-fill')] as HTMLElement[]
    expect(fills.map((f) => [f.className, f.style.width])).toEqual([['meter-fill', '10%'], ['meter-fill hot', '90%'], ['meter-fill', '0%']])
  })
  it('waits for two days before drawing the account line', () => {
    render(<EquityLine daily={account.daily.slice(0, 1)} capital={500000} />)
    expect(screen.getByText('The line starts after the second trading day.')).toBeInTheDocument()
    const flat = [{ day: '2026-12-07', equity: '500000.00' }, { day: '2026-12-08', equity: '500000.00' }]
    render(<EquityLine daily={flat} capital={500000} />)
    expect(screen.getByRole('img')).toBeInTheDocument()
  })
  it('shows a losing or flat trade without a conviction, and parts that are missing', () => {
    const { container } = render(<OpenTrade trade={{ ...open, unrealised: '-20.00', conviction: null }} />)
    expect(container.querySelector('.loss')).toHaveTextContent('−₹20')
    expect(screen.queryByText('Why it chose this trade')).toBeNull()
    render(<OpenTrade trade={{ ...open, unrealised: '0.00' }} />)
    expect(screen.getByText('+₹0')).toHaveClass('flat')
    const { container: none } = render(<Parts candidate={{ ...open.conviction!, parts: undefined }} />)
    expect(none.querySelectorAll('li')).toHaveLength(0)
  })
  it('lists closed trades, with a dash for a missing conviction, or says there are none', () => {
    render(<ClosedTable closed={[{ ...MOCK_AGENT.closed![0]!, conviction: null }]} />)
    expect(screen.getByText('–')).toBeInTheDocument()
    render(<ClosedTable closed={[]} />)
    expect(screen.getByText('No closed trades yet.')).toBeInTheDocument()
  })
  it('leaves out a missing market and dashes missing walls', () => {
    const { container } = render(<MarketCard market={null} />)
    expect(container).toBeEmptyDOMElement()
    render(<MarketCard market={{ ...MOCK_AGENT.market!, putWall: null, callWall: null, putCallRatio: null }} />)
    expect(screen.getAllByText('–')).toHaveLength(3)
  })
  it('shows a hit limit, nothing open and no market', () => {
    const snapshot: AgentSnapshot = { ...MOCK_AGENT, account: { ...account, limitHit: true, equity: '499000.00' }, open: undefined, market: undefined, closed: undefined }
    render(<Overview snapshot={snapshot} onChange={() => undefined} />)
    expect(screen.getByText('A loss limit is hit')).toBeInTheDocument()
    expect(screen.getByText('Open trades (0)')).toBeInTheDocument()
    expect(screen.getByText('Nothing open.')).toBeInTheDocument()
    expect(screen.queryByText(/Market at the close/)).toBeNull()
    expect(screen.getByText('No closed trades yet.')).toBeInTheDocument()
  })
})

describe('tab pieces at their edges', () => {
  it('shows the rule details when a decision has no reason', () => {
    render(<ul><DecisionItem decision={{ ...MOCK_AGENT.decisions![5]!, reason: '' }} /></ul>)
    expect(screen.getByText('policy proposed nothing')).toBeInTheDocument()
  })
  it('shows holidays, and copes without data or a run time', () => {
    render(<DataHealth snapshot={{ ...MOCK_AGENT, data: { ...MOCK_AGENT.data!, holidays: ['2026-12-08'] } }} />)
    expect(screen.getByText('8 Dec 2026')).toBeInTheDocument()
    render(<DataHealth snapshot={{ status: 'starting', killSwitch: false }} />)
    expect(screen.getAllByText('–').length).toBeGreaterThanOrEqual(3)
    expect(screen.getByText('0')).toBeInTheDocument()
  })
})

describe('learning with only wins so far', () => {
  it('dashes the losing column', () => {
    render(<Learning snapshot={{ ...MOCK_AGENT, closed: [MOCK_AGENT.closed![0]!] }} />)
    expect(screen.getAllByText('–').length).toBeGreaterThanOrEqual(6)
  })
})
