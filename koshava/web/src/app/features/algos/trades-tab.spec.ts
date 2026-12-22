import { results, trade } from '../../../testing/fixtures';
import { render, text } from '../../../testing/render';
import { lakhs } from '../../core/format';
import { TradesTab } from './trades-tab';

describe('TradesTab', () => {
  it('lists trades newest first with result and what each could lose', async () => {
    const r = results({ trades: [trade({ entry: '2024-01-05', rupees: -5000 }), trade({ entry: '2026-11-02' })] });
    const { el, f } = render(TradesTab, { results: r });
    await f.whenStable();
    const rows = el.querySelectorAll('tbody tr');
    expect(rows.length).toBe(2);
    expect(text(rows[0])).toContain('2 Nov 2026');
    expect(text(rows[0])).toContain('+₹1,50,473');
    expect(rows[1].querySelector('.neg')).not.toBeNull();
    expect(text(rows[0])).toContain(lakhs(-(200 - 20) * 7475));
    const track = (f.componentInstance as unknown as { track: (i: number, t: { entry: string; side: string }) => string }).track;
    expect(track(0, { entry: '2026-11-02', side: 'PUT' })).toBe('2026-11-02PUT');
  });
});
