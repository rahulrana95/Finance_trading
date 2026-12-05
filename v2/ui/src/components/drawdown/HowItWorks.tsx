import { HOW_IT_WORKS, SCREEN_CAVEAT } from '../../constants'

export function HowItWorks() {
  return (
    <section className="card">
      <h2>How it works</h2>
      <ol className="how">
        {HOW_IT_WORKS.map((line) => <li key={line}>{line}</li>)}
      </ol>
      <p className="muted small">{SCREEN_CAVEAT}</p>
    </section>
  )
}
