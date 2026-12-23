import { HttpTestingController } from '@angular/common/http/testing';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { By } from '@angular/platform-browser';

import { card, decision, detail, stockDetail, stockResults } from '../../../testing/fixtures';
import { fixedClock } from '../../../testing/clock';
import { render, text } from '../../../testing/render';
import { AlgoStore } from '../../core/algo.store';
import { AlgoCard } from '../../core/api.types';
import { Action, Market } from '../../core/contract';
import { AlgoDetailPage, TABS } from './algo-detail';
import { EntryTicket } from './entry-ticket';
import { Tabs } from 'primeng/tabs';

describe('AlgoDetailPage', () => {
  const cards = signal<AlgoCard[]>([]);
  const market = signal<Market | null>(Market.OPEN);
  const store = { byId: (id: string) => cards().find((c) => c.id === id), market };

  async function page(id = 'trend-rider') {
    const r = render(AlgoDetailPage, { id }, [fixedClock(), { provide: AlgoStore, useValue: store }]);
    const http = TestBed.inject(HttpTestingController);
    TestBed.tick();
    return { ...r, http };
  }

  beforeEach(() => cards.set([]));

  it('shows skeletons while loading, then the algo', async () => {
    const { el, f, http } = await page();
    expect(el.querySelector('.loading')).not.toBeNull();
    http.expectOne('/api/algos/trend-rider').flush(detail());
    await f.whenStable();
    f.detectChanges();
    const t = text(el);
    expect(t).toContain('Trend Rider');
    expect(t).toContain('Paper candidate');
    expect(t).toContain('Trades 2');
    expect(el.querySelector('k-today-card')).not.toBeNull();
    expect(el.querySelector('k-overview-tab')).not.toBeNull();
  });

  it('shows the stock list instead of strikes for a stock algo', async () => {
    const { el, f, c, http } = await page('momentum-rider');
    http.expectOne('/api/algos/momentum-rider').flush(stockDetail({ results: stockResults() }));
    await f.whenStable();
    f.detectChanges();
    expect(el.querySelector('k-stock-card')).not.toBeNull();
    expect(el.querySelector('k-today-card')).toBeNull();
    expect(el.querySelector('k-entry-ticket')).toBeNull();
    expect(text(el)).toContain('Alerts 1');
    expect(text(el)).toContain('Trades 4');
    c.setTab(TABS.TRADES);
    f.detectChanges();
    await f.whenStable();
    expect(el.querySelector('k-stock-trades-tab')).not.toBeNull();
    expect(el.querySelector('k-trades-tab')).toBeNull();
    c.setTab(TABS.RULES);
    f.detectChanges();
    await f.whenStable();
    expect(text(el)).toContain('delivery, long only');
  });

  it("prefers the list's fresher answer for today", async () => {
    cards.set([card({ today: decision({ action: Action.ENTER }) })]);
    const { el, f, http } = await page();
    http.expectOne('/api/algos/trend-rider').flush(detail());
    await f.whenStable();
    f.detectChanges();
    expect(text(el)).toContain('Enter today');
    expect(text(el)).toContain('Alerts 1');
  });

  it('switches tabs and opens the ticket', async () => {
    const { el, f, c, http } = await page();
    http.expectOne('/api/algos/trend-rider').flush(detail({ results: null, rules: ['Rule one'] }));
    await f.whenStable();
    f.detectChanges();
    f.debugElement.query(By.directive(Tabs)).componentInstance.updateValue(TABS.RULES);
    f.detectChanges();
    await f.whenStable();
    expect(text(el)).toContain('Rule one');
    c.setTab(TABS.ALERTS);
    f.detectChanges();
    await f.whenStable();
    expect(text(el)).toContain('Nothing needs your attention');
    c.setTab(undefined);
    expect((c as unknown as { tab(): string }).tab()).toBe(TABS.OVERVIEW);
    el.querySelector<HTMLButtonElement>('.ticket')!.click();
    f.detectChanges();
    const open = (c as unknown as { ticketOpen(): boolean }).ticketOpen;
    expect(open()).toBe(true);
    f.debugElement.query(By.directive(EntryTicket)).componentInstance.visible.set(false);
    expect(open()).toBe(false);
    document.body.querySelectorAll('.p-dialog-mask').forEach((m) => m.remove());
  });

  it('says so when the algo does not exist', async () => {
    const { el, f, http } = await page('nope');
    http.expectOne('/api/algos/nope').flush({}, { status: 404, statusText: 'x' });
    await f.whenStable();
    f.detectChanges();
    expect(text(el)).toContain('No algo with that name');
  });

  it('offers a retry when the server fails', async () => {
    const { el, f, http } = await page();
    http.expectOne('/api/algos/trend-rider').flush({}, { status: 500, statusText: 'x' });
    await f.whenStable();
    f.detectChanges();
    expect(text(el)).toContain('Could not load this algo');
    el.querySelector<HTMLButtonElement>('.state button')!.click();
    TestBed.tick();
    http.expectOne('/api/algos/trend-rider').flush(detail());
    await f.whenStable();
    f.detectChanges();
    expect(text(el)).toContain('Paper candidate');
  });

  it('has no alerts and no stage before data arrives', async () => {
    const { c } = await page();
    const i = c as unknown as { alerts(): unknown[]; stage(): string };
    expect(i.alerts()).toEqual([]);
    expect(i.stage()).toBe('');
  });
});
