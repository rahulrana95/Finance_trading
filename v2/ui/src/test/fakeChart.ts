// Stand-in for KLineChart in tests: jsdom has no canvas. Bars sit 10px apart.
import type { KLineData } from 'klinecharts'

export const BAR_PX = 10
type Cb = () => void
interface FakeIndicator {
  name: string
  calcParams: number[]
  figures: { key: string }[]
  result: Record<string, number | null>[]
}

export const fake = {
  data: [] as KLineData[],
  indicators: new Map<string, FakeIndicator>(),
  actions: [] as Cb[],
  /** Indicators the chart pretends it could not find. */
  missing: new Set<string>(),
  range: { from: 0, to: 0 },
  resized: 0,
  disposed: 0,
  reset() {
    this.data = []
    this.indicators.clear()
    this.actions = []
    this.missing.clear()
    this.range = { from: 0, to: 0 }
    this.resized = 0
    this.disposed = 0
  },
}

const id = (pane: string, name: string) => `${pane}/${name}`

export const fakeKlinecharts = {
  ActionType: { OnVisibleRangeChange: 'onVisibleRangeChange' },
  dispose: () => {
    fake.disposed += 1
  },
  init: () => ({
    subscribeAction: (_: string, cb: Cb) => fake.actions.push(cb),
    resize: () => {
      fake.resized += 1
    },
    applyNewData: (data: KLineData[]) => {
      fake.data = data
      fake.range = { from: 0, to: data.length }
    },
    getDataList: () => fake.data,
    getVisibleRange: () => fake.range,
    createIndicator: (v: { name: string; calcParams: number[] }, _stack: boolean, pane: { id: string }, done: Cb) => {
      const key = v.name.toLowerCase()
      fake.indicators.set(id(pane.id, v.name), {
        ...v,
        figures: [{ key }],
        result: fake.data.map((d, i) => ({ [key]: i === 0 ? null : d.close - 100 })),
      })
      done()
    },
    removeIndicator: (pane: string, name: string) => fake.indicators.delete(id(pane, name)),
    getIndicatorByPaneId: (pane: string, name: string) => (fake.missing.has(name) ? null : (fake.indicators.get(id(pane, name)) ?? null)),
    convertFromPixel: (points: { x: number }[]) => points.map((p) => ({ timestamp: fake.data[Math.floor(p.x / BAR_PX)]?.timestamp })),
    convertToPixel: (p: { timestamp: number }) => {
      const i = fake.data.findIndex((d) => d.timestamp === p.timestamp)
      return i < 0 ? {} : { x: i * BAR_PX }
    },
  }),
}
