import { useState } from 'react'
import { INDICATOR_CATALOG } from '../../constants'
import type { ChartIndicator } from './PriceChart'

/** "9, 21, 200" -> [9, 21, 200]; undefined when any part is not a number above 0. */
export function parseParams(text: string): number[] | undefined {
  const parts = text.split(/[\s,]+/).filter(Boolean)
  const nums = parts.map(Number)
  return nums.length && nums.every((n) => Number.isFinite(n) && n > 0) ? nums : undefined
}

function Settings({ item, onChange }: { item: ChartIndicator; onChange: (params: number[]) => void }) {
  const [text, setText] = useState(item.params.join(', '))
  const [bad, setBad] = useState(false)
  const apply = () => {
    const params = parseParams(text)
    setBad(!params)
    if (params) onChange(params)
  }
  return (
    <label className="ind-settings">
      <span className="small muted">{item.name} settings</span>
      <input
        aria-label={`${item.name} settings`}
        aria-invalid={bad}
        value={text}
        onChange={(e) => setText(e.target.value)}
        onBlur={apply}
        onKeyDown={(e) => e.key === 'Enter' && apply()}
      />
    </label>
  )
}

export function IndicatorPicker({ value, onChange }: { value: ChartIndicator[]; onChange: (next: ChartIndicator[]) => void }) {
  const on = (name: string) => value.find((v) => v.name === name)
  const toggle = (c: (typeof INDICATOR_CATALOG)[number]) =>
    onChange(on(c.name) ? value.filter((v) => v.name !== c.name) : [...value, { name: c.name, params: [...c.params], pane: c.pane }])
  return (
    <div className="indicators">
      <div className="chips" role="group" aria-label="Indicators">
        {INDICATOR_CATALOG.map((c) => (
          <button key={c.name} type="button" className={on(c.name) ? 'chip on' : 'chip'} aria-pressed={Boolean(on(c.name))} title={c.label} onClick={() => toggle(c)}>
            {c.name}
          </button>
        ))}
      </div>
      {value.length > 0 && (
        <div className="ind-settings-row">
          {value.map((item) => (
            <Settings key={item.name} item={item} onChange={(params) => onChange(value.map((v) => (v.name === item.name ? { ...v, params } : v)))} />
          ))}
        </div>
      )}
    </div>
  )
}
