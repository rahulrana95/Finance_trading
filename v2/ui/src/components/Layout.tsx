import { useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { api, LIVE } from '../api'
import { ALGO_GROUPS, ALGOS, ROUTES, type AlgoGroup } from '../constants'
import { bannerText } from '../lib/format'
import { useAsync } from '../lib/useAsync'
import { rank } from '../lib/verdict'

export function Logo() {
  return (
    <span className="logo">
      <svg aria-hidden="true" width="24" height="24" viewBox="0 0 28 28" fill="none">
        <rect x="1" y="1" width="26" height="26" rx="7" fill="#1D4F5C" />
        <path d="M7 18l4.5-5 3.5 3 6-7" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      Steady
    </span>
  )
}

/** "3 buys" when the latest scan has Buys, otherwise "Watching". */
export function useDrawdownBadge(): string | undefined {
  const { data } = useAsync(() => api.getScreen(), [])
  if (!data?.screen) return undefined
  const buys = rank(data.screen).filter((i) => i.verdict === 'buy').length
  return buys ? `${buys} buys` : 'Watching'
}

const linkClass = ({ isActive }: { isActive: boolean }) => (isActive ? 'side-link on' : 'side-link')

export function Layout() {
  const { session, signOut } = useAuth()
  const [find, setFind] = useState('')
  const badge = useDrawdownBadge()
  const words = find.trim().toLowerCase()
  const shown = ALGOS.filter((a) => !words || a.name.toLowerCase().includes(words))
  return (
    <div className="shell">
      <nav className="side" aria-label="Main">
        <Logo />
        <input type="search" aria-label="Find an algo" placeholder="Find an algo" value={find} onChange={(e) => setFind(e.target.value)} />
        <NavLink to={ROUTES.algos} end className={linkClass}>All algos</NavLink>
        <div className="side-group">
          <p className="side-title">Analyse</p>
          <NavLink to={ROUTES.charts} className={linkClass}>Live charts</NavLink>
          <NavLink to={ROUTES.recordings} className={linkClass}>Recordings</NavLink>
        </div>
        {(Object.keys(ALGO_GROUPS) as AlgoGroup[]).map((group) => {
          const algos = shown.filter((a) => a.group === group)
          return (
            algos.length > 0 && (
              <div key={group} className="side-group">
                <p className="side-title">{ALGO_GROUPS[group]}</p>
                {algos.map((a) =>
                  a.to ? (
                    <NavLink key={a.name} to={a.to} className={linkClass}>
                      <span>{a.name}</span>
                      {badge && a.to === ROUTES.drawdownReversion && <span className="side-badge">{badge}</span>}
                    </NavLink>
                  ) : (
                    <span key={a.name} className="side-link planned">{a.name}<span className="side-badge muted">Planned</span></span>
                  ),
                )}
              </div>
            )
          )
        })}
        <div className="side-foot">
          <span className="muted small">{session?.email}</span>
          <button type="button" className="link-button" onClick={signOut}>
            Sign out
          </button>
        </div>
      </nav>
      <main className="main">
        <div className="banner" role="note">
          {bannerText(LIVE)}
        </div>
        <Outlet />
      </main>
    </div>
  )
}
