import type { DayClose } from '../../api/types'
import { MOVE_NOTE } from '../../constants'
import { matchWord, moveWithNifty } from '../../lib/episodes'
import { monthYear, signed } from '../../lib/format'

/** How the stock moves with Nifty, and what it did in every Nifty fall of 10% or more. */
export function NiftyMove({ stock, nifty }: { stock: DayClose[]; nifty: DayClose[] }) {
  const move = moveWithNifty(stock, nifty)
  if (!move) return <p className="muted small">Not enough shared history with Nifty to compare.</p>
  const note = move.swing > 1.2 ? ', so expect sharper falls than the market' : move.swing < 0.8 ? ', calmer than the market' : ''
  return (
    <>
      <p className="small">
        Over the last 3 years it moved <b>{matchWord(move.match)}</b> with Nifty (match {move.match.toFixed(2)} out of 1). In a week Nifty <b>fell 1%</b>, it
        moved <b>{signed(-move.onDown, 1)}</b> on average; in a week Nifty <b>rose 1%</b>, it moved <b>{signed(move.onUp, 1)}</b>. Overall it swings{' '}
        <b>{move.swing.toFixed(1)}×</b> as much as Nifty{note}.
      </p>
      <p className="muted small">{MOVE_NOTE}</p>
      {move.falls.length > 0 && (
        <div className="table-wrap">
          <table className="mini" aria-label="Nifty falls of 10% or more">
            <thead>
              <tr><th>Every Nifty fall of 10%+ on this chart</th><th className="right">Nifty</th><th className="right">This stock, same days</th><th className="right">Times Nifty</th></tr>
            </thead>
            <tbody>
              {move.falls.map((f) => (
                <tr key={f.from}>
                  <td>{monthYear(f.from)} → {monthYear(f.to)}</td>
                  <td className="right loss">{signed(f.niftyPct)}</td>
                  <td className={f.stockPct < 0 ? 'right loss' : 'right gain'}>{signed(f.stockPct)}</td>
                  <td className="right">{(f.stockPct / f.niftyPct).toFixed(1)}×</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}
