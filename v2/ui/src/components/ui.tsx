import type { ReactNode } from 'react'

export function Card({ title, aside, children }: { title?: string; aside?: ReactNode; children: ReactNode }) {
  return (
    <section className="card">
      {(title || aside) && (
        <div className="card-head">
          {title && <h2>{title}</h2>}
          {aside}
        </div>
      )}
      {children}
    </section>
  )
}

export function Pill({ kind, children }: { kind: 'neutral' | 'good' | 'warn' | 'bad' | 'accent'; children: ReactNode }) {
  return <span className={`pill pill-${kind}`}>{children}</span>
}

export function State({ loading, error, empty, children }: { loading: boolean; error?: string; empty?: string | false; children: ReactNode }) {
  if (loading) return <p className="muted" role="status">Loading…</p>
  if (error) return <p className="error" role="alert">{error}</p>
  if (empty) return <p className="muted">{empty}</p>
  return <>{children}</>
}

