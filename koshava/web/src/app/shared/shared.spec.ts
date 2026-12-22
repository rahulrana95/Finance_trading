import { Type, signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';

import { YearResult } from '../core/api.types';
import { CopyService } from '../core/copy.service';
import { ThemeService } from '../core/theme.service';
import { Action } from '../core/contract';
import { ACTION_LABEL, ActionChip } from './action-chip';
import { COPIED_MS, CopyButton } from './copy-button';
import { Logo } from './logo';
import { RisingChart } from './rising-chart';
import { ThemeToggle } from './theme-toggle';
import { YearChart } from './year-chart';

function render<T>(type: Type<T>, inputs: Record<string, unknown> = {}) {
  const f = TestBed.createComponent(type);
  for (const [k, v] of Object.entries(inputs)) {
    f.componentRef.setInput(k, v);
  }
  f.detectChanges();
  return { f, el: f.nativeElement as HTMLElement };
}

describe('Logo', () => {
  it('shows the word by default and can hide it', () => {
    expect(render(Logo).el.textContent).toContain('Koshava');
    const { el } = render(Logo, { word: false, size: 20 });
    expect(el.textContent).not.toContain('Koshava');
    expect(el.querySelector('svg')!.getAttribute('width')).toBe('20');
  });
});

describe('ActionChip', () => {
  it('labels each action and styles enter and error', () => {
    for (const a of Object.values(Action)) {
      const span = render(ActionChip, { action: a }).el.querySelector('span')!;
      expect(span.textContent).toBe(ACTION_LABEL[a]);
      expect(span.classList.contains('enter')).toBe(a === Action.ENTER);
      expect(span.classList.contains('error')).toBe(a === Action.ERROR);
    }
  });
});

describe('YearChart', () => {
  const y = (year: number, roiPct: number): YearResult => ({ year, roiPct, trades: 1, won: 1, worstTrade: 0 });

  it('draws one bar per year, losing years in orange, with labels and a summary', () => {
    const { el } = render(YearChart, { years: [y(2024, 12.5), y(2025, -3.2)] });
    const groups = el.querySelectorAll('g');
    expect(groups.length).toBe(2);
    expect(groups[1].classList.contains('loss')).toBe(true);
    expect(el.textContent).toContain('+12.5%');
    expect(el.textContent).toContain('−3.2%');
    expect(el.querySelector('svg')!.getAttribute('aria-label')).toBe('Return by year: 2024 +12.5%, 2025 −3.2%');
  });

  it('has no bottom label when every year is up, and copes with all-zero or no years', () => {
    const up = render(YearChart, { years: [y(2024, 5)] }).el;
    expect(up.querySelectorAll('text.axis').length).toBe(3);
    const flat = render(YearChart, { years: [y(2024, 0)] }).el;
    expect(flat.querySelector('rect')!.getAttribute('height')).toBe('1');
    expect(render(YearChart, { years: [] }).el.querySelectorAll('g').length).toBe(0);
  });
});

describe('CopyButton', () => {
  afterEach(() => vi.useRealTimers());

  async function click(ok: boolean) {
    vi.useFakeTimers();
    TestBed.configureTestingModule({ providers: [{ provide: CopyService, useValue: { copy: async () => ok } }] });
    const { f, el } = render(CopyButton, { text: 'NIFTY 29 DEC 25050 PE' });
    const spy = vi.spyOn(f.componentInstance, 'copy');
    el.querySelector('button')!.click();
    await spy.mock.results[0].value;
    f.detectChanges();
    return { f, el };
  }

  it('says Copied, then resets', async () => {
    const { f, el } = await click(true);
    expect(el.textContent).toContain('Copied');
    vi.advanceTimersByTime(COPIED_MS);
    f.detectChanges();
    expect(el.querySelector('.state')!.textContent).toBe('Copy');
    expect(el.querySelector('button')!.getAttribute('aria-label')).toBe('Copy NIFTY 29 DEC 25050 PE');
  });

  it('asks the person to copy by hand when the browser refuses', async () => {
    const { el } = await click(false);
    expect(el.textContent).toContain('Select and copy');
  });
});

describe('RisingChart', () => {
  it('renders a decorative chart hidden from screen readers', () => {
    expect(render(RisingChart).el.querySelector('svg')!.getAttribute('aria-hidden')).toBe('true');
  });
});

describe('ThemeToggle', () => {
  it('shows the opposite theme as the action and toggles', () => {
    const dark = signal(false);
    const toggle = vi.fn(() => dark.update((d) => !d));
    TestBed.configureTestingModule({ providers: [{ provide: ThemeService, useValue: { dark, toggle } }] });
    const { f, el } = render(ThemeToggle);
    const btn = el.querySelector('button')!;
    expect(btn.getAttribute('aria-label')).toBe('Use dark theme');
    btn.click();
    f.detectChanges();
    expect(toggle).toHaveBeenCalled();
    expect(btn.getAttribute('aria-label')).toBe('Use light theme');
    expect(btn.getAttribute('aria-pressed')).toBe('true');
  });
});

