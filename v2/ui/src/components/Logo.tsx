import { useState } from 'react'
import { LOGOS_URL } from '../constants'

/** First letters of the first two words, e.g. "Tata Motors" → "TM". */
export const initials = (name: string): string =>
  name.split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w.charAt(0).toUpperCase()).join('')

/** The company's website icon, or its initials when there is none. Decorative: the name is next to it. */
export function Logo({ symbol, name }: { symbol: string; name: string }) {
  const [missing, setMissing] = useState(false)
  if (missing) return <span className="co-logo co-logo-text" aria-hidden="true">{initials(name)}</span>
  return <img className="co-logo" src={`${LOGOS_URL}/${encodeURIComponent(symbol)}`} alt="" loading="lazy" width={28} height={28} onError={() => setMissing(true)} />
}
