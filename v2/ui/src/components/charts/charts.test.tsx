import { act, createRef } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { Bar } from '../../api/types'
import { BAR_PX, fake } from '../../test/fakeChart'
import { IndicatorPicker, parseParams } from './IndicatorPicker'
import { PriceChart, type ChartIndicator, type PriceChartHandle } from './PriceChart'

const bars: Bar[] = Array.from({ length: 10 }, (_, i) => ({ t: 1000 * (i + 1), o: 100 + i, h: 101 + i, l: 99 + i, c: 100 + i, v: 5 }))
const macd: ChartIndicator = { name: 'MACD', params: [12, 26, 9], pane: 'sub' }
const ema: ChartIndicator = { name: 'EMA', params: [9], pane: 'main' }

function chart(props: Partial<Parameters<typeof PriceChart>[0]> = {}) {
  const ref = createRef<PriceChartHandle>()
  const onSelect = vi.fn()
  const onCalc = vi.fn()
  const all = { bars, indicators: [ema, macd], recording: false, periods: [], onSelect, onCalc, ...props }
  const view = render(<PriceChart ref={ref} {...all} />)
  return { ref, onSelect, onCalc, view, all }
}

describe('PriceChart', () => {
  it('draws the bars and indicators and reads back every value with its settings', () => {
    const { ref, onCalc } = chart()
    expect(fake.data[0]).toEqual({ timestamp: 1000, open: 100, high: 101, low: 99, close: 100, volume: 5 })
    expect([...fake.indicators.keys()]).toEqual(['candle_pane/EMA', 'pane_MACD/MACD'])
    expect(onCalc).toHaveBeenCalled()
    const reading = ref.current!.read()
    expect(reading.settings).toEqual([{ name: 'EMA', params: [9], figures: ['ema'] }, { name: 'MACD', params: [12, 26, 9], figures: ['macd'] }])
    expect(reading.results.MACD![1]).toEqual({ macd: 1 })
  })
  it('leaves out an indicator the chart cannot find', () => {
    const { ref } = chart()
    fake.missing.add('EMA')
    expect(ref.current!.read().settings.map((s) => s.name)).toEqual(['MACD'])
  })
  it('swaps indicators when the settings change, and only then', () => {
    const { view, all } = chart()
    view.rerender(<PriceChart {...all} indicators={[{ ...macd, params: [5, 10, 3] }]} />)
    expect([...fake.indicators.values()].map((i) => i.calcParams)).toEqual([[5, 10, 3]])
  })
  it('tells what is on screen, and nothing when there are no bars', () => {
    const { ref, view, all } = chart()
    fake.range = { from: 2, to: 5 }
    expect(ref.current!.visible()).toEqual({ start: 3000, end: 5000 })
    view.rerender(<PriceChart ref={ref} {...all} bars={[]} />)
    expect(ref.current!.visible()).toBeUndefined()
  })
  it('fits the window, redraws when scrolled, and lets go of the chart when closed', () => {
    const { view } = chart({ periods: [{ start: 2000, end: 4000 }, { start: 99, end: 4000 }] })
    act(() => {
      window.dispatchEvent(new Event('resize'))
      fake.actions.forEach((a) => a())
    })
    expect(fake.resized).toBe(1)
    view.unmount()
    expect(fake.disposed).toBe(1)
  })
  it('shades saved periods it can place, numbered', () => {
    const { view } = chart({ periods: [{ start: 2000, end: 4000 }, { start: 99, end: 4000 }, { start: 5000, end: 5000 }] })
    const bands = view.container.querySelectorAll('.band')
    expect(bands).toHaveLength(2)
    expect((bands[0] as HTMLElement).style.left).toBe(`${BAR_PX}px`)
    expect((bands[0] as HTMLElement).style.width).toBe(`${2 * BAR_PX}px`)
    expect((bands[1] as HTMLElement).style.width).toBe('2px')
    expect(bands[1]!.textContent).toBe('3')
  })
  it('picks a period by dragging when recording, either way round', () => {
    const { onSelect } = chart({ recording: true })
    const layer = screen.getByTestId('record-layer')
    fireEvent.pointerDown(layer, { clientX: 65 })
    fireEvent.pointerMove(layer, { clientX: 15 })
    expect(layer.querySelector('.drafting')).not.toBeNull()
    fireEvent.pointerUp(layer)
    expect(onSelect).toHaveBeenCalledWith({ start: 2000, end: 7000 })
  })
  it('ignores a click, a drag off the bars, and moves with no drag', () => {
    const { onSelect } = chart({ recording: true })
    const layer = screen.getByTestId('record-layer')
    fireEvent.pointerMove(layer, { clientX: 5 })
    fireEvent.pointerUp(layer)
    fireEvent.pointerDown(layer, { clientX: 25 })
    fireEvent.pointerUp(layer)
    fireEvent.pointerDown(layer, { clientX: 25 })
    fireEvent.pointerMove(layer, { clientX: 500 })
    fireEvent.pointerLeave(layer)
    expect(onSelect).not.toHaveBeenCalled()
  })
})

describe('IndicatorPicker', () => {
  it('reads settings typed with commas or spaces, and refuses anything else', () => {
    expect(parseParams('9, 21 200')).toEqual([9, 21, 200])
    for (const bad of ['', 'a', '0', '-3', '9,x']) expect(parseParams(bad)).toBeUndefined()
  })
  it('turns indicators on and off with their usual settings', async () => {
    const onChange = vi.fn()
    const view = render(<IndicatorPicker value={[macd]} onChange={onChange} />)
    const user = userEvent.setup()
    await user.click(screen.getByRole('button', { name: 'RSI' }))
    expect(onChange).toHaveBeenLastCalledWith([macd, { name: 'RSI', params: [14], pane: 'sub' }])
    expect(screen.getByRole('button', { name: 'MACD' })).toHaveAttribute('aria-pressed', 'true')
    await user.click(screen.getByRole('button', { name: 'MACD' }))
    expect(onChange).toHaveBeenLastCalledWith([])
    view.rerender(<IndicatorPicker value={[]} onChange={onChange} />)
    expect(screen.queryByLabelText('MACD settings')).toBeNull()
  })
  it('changes settings on Enter or on leaving the box, and marks bad ones', async () => {
    const onChange = vi.fn()
    render(<IndicatorPicker value={[ema, macd]} onChange={onChange} />)
    const user = userEvent.setup()
    const box = screen.getByLabelText('MACD settings')
    await user.clear(box)
    await user.type(box, '5,10,3{Enter}')
    expect(onChange).toHaveBeenLastCalledWith([ema, { ...macd, params: [5, 10, 3] }])
    await user.clear(box)
    await user.type(box, 'x')
    await user.tab()
    expect(box).toHaveAttribute('aria-invalid', 'true')
    expect(onChange).toHaveBeenCalledTimes(1)
    await user.type(box, 'y')
    expect(onChange).toHaveBeenCalledTimes(1)
  })
})
