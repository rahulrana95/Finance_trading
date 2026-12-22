import { Link } from 'react-router-dom'
import { ALGO_GROUPS, ALGOS, ROUTES } from '../constants'
import { useDrawdownBadge } from '../components/Layout'

/** Every algo on one page: what it does and what it says today. */
export function AllAlgos() {
  const badge = useDrawdownBadge()
  return (
    <>
      <header className="page-head">
        <div>
          <h1>All algos</h1>
          <p className="muted">Each algo scans on its own and only suggests; nothing is sent to a broker.</p>
        </div>
      </header>
      <section className="card">
        <div className="table-wrap">
          <table aria-label="All algos">
            <thead><tr><th>Algo</th><th>Kind</th><th>Today</th><th>What it does</th></tr></thead>
            <tbody>
              {ALGOS.map((a) => (
                <tr key={a.name}>
                  <td className="strong">{a.to ? <Link to={a.to}>{a.name}</Link> : a.name}</td>
                  <td>{ALGO_GROUPS[a.group]}</td>
                  <td>{a.to === ROUTES.drawdownReversion ? (badge ?? '–') : a.to ? 'Paper trading' : 'Planned'}</td>
                  <td className="muted">{a.about}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  )
}
