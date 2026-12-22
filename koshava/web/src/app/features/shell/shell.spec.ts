import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { Router, provideRouter } from '@angular/router';
import { Component } from '@angular/core';

import { card, list } from '../../../testing/fixtures';
import { render, text } from '../../../testing/render';
import { AlgoStore } from '../../core/algo.store';
import { AlgoList, Me } from '../../core/api.types';
import { AuthService } from '../../core/auth.service';
import { Market, Mode } from '../../core/contract';
import { Shell } from './shell';

@Component({ template: 'detail' })
class Blank {}

describe('Shell', () => {
  const data = signal<AlgoList | null>(null);
  const error = signal<string | null>(null);
  const me = signal<Me | null | undefined>({ email: 'owner@example.com', mode: Mode.PAPER });
  const store = {
    data,
    error,
    algos: () => data()?.algos ?? [],
    market: () => data()?.market ?? null,
    start: vi.fn(),
    stop: vi.fn(),
    load: vi.fn(),
  };
  const auth = { me, signOut: vi.fn().mockResolvedValue(undefined) };

  function shell() {
    const r = render(Shell, {}, [
      { provide: AlgoStore, useValue: store },
      { provide: AuthService, useValue: auth },
      provideRouter([{ path: 'algos/:id', component: Blank }, { path: '**', component: Blank }]),
    ]);
    return { ...r, router: TestBed.inject(Router) };
  }

  beforeEach(() => {
    data.set(null);
    error.set(null);
    me.set({ email: 'owner@example.com', mode: Mode.PAPER });
    store.start.mockClear();
    store.stop.mockClear();
  });

  it('starts refreshing, shows placeholders, then the list; stops when closed', () => {
    const { el, f } = shell();
    expect(store.start).toHaveBeenCalled();
    expect(el.querySelectorAll('.row.ph').length).toBe(5);
    data.set(list());
    f.detectChanges();
    const rows = el.querySelectorAll('a.row');
    expect(rows.length).toBe(2);
    expect(text(rows[0])).toContain('Trend Rider');
    expect(rows[0].getAttribute('href')).toBe('/algos/trend-rider');
    expect(text(el)).toContain('Market open');
    expect(text(el)).toContain('Paper');
    expect(el.querySelector('.avatar')!.textContent!.trim()).toBe('O');
    f.destroy();
    expect(store.stop).toHaveBeenCalled();
  });

  it('shows an error banner with retry, an empty list, and a closed market', () => {
    const { el, f } = shell();
    error.set('down');
    f.detectChanges();
    expect(text(el)).toContain('down');
    el.querySelector<HTMLButtonElement>('.banner button')!.click();
    expect(store.load).toHaveBeenCalled();
    error.set(null);
    data.set(list({ algos: [], market: Market.CLOSED }));
    f.detectChanges();
    expect(text(el)).toContain('No algos yet');
    expect(text(el)).toContain('Market closed');
  });

  it('marks the detail view open on an algo page (for the phone layout)', async () => {
    data.set(list({ algos: [card()] }));
    const { el, f, router } = shell();
    expect(el.querySelector('.body')!.classList.contains('detail')).toBe(false);
    await router.navigateByUrl('/algos/trend-rider');
    f.detectChanges();
    expect(el.querySelector('.body')!.classList.contains('detail')).toBe(true);
  });

  it('hides the paper badge in live mode and copes with no user', () => {
    me.set({ email: 'x@y.z', mode: Mode.LIVE });
    const { el, f } = shell();
    expect(el.querySelector('.paper')).toBeNull();
    me.set(null);
    f.detectChanges();
    expect(el.querySelector('.avatar')!.textContent!.trim()).toBe('?');
    expect(el.querySelector('.paper')).not.toBeNull();
  });

  it('signs out from the account menu and goes home', async () => {
    const { c, router, el, f } = shell();
    el.querySelector<HTMLButtonElement>('.avatar')!.click();
    f.detectChanges();
    const go = vi.spyOn(router, 'navigateByUrl').mockResolvedValue(true);
    const items = (c as unknown as { menu(): { label?: string; command?: () => void }[] }).menu();
    expect(items[0].label).toBe('owner@example.com');
    items[2].command!();
    await vi.waitFor(() => expect(go).toHaveBeenCalledWith('/'));
    expect(auth.signOut).toHaveBeenCalled();
  });
});
