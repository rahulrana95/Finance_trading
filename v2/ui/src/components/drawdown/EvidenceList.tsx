import type { Evidence } from '../../api/types'

export function EvidenceList({ items }: { items: Evidence[] }) {
  return (
    <ul className="evidence">
      {items.map((e) => (
        <li key={e.label}>
          <span className={e.met ? 'met' : 'unmet'} aria-label={e.met ? 'Yes' : 'No'}>{e.met ? '✓' : '✗'}</span>
          <span><span className="strong">{e.label}.</span> {e.detail}</span>
        </li>
      ))}
    </ul>
  )
}
