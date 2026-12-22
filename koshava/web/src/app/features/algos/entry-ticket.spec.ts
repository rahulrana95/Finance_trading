import { By } from '@angular/platform-browser';
import { NgModel } from '@angular/forms';
import { Dialog } from 'primeng/dialog';

import { decision } from '../../../testing/fixtures';
import { fixedClock } from '../../../testing/clock';
import { render, text } from '../../../testing/render';
import { Action, C, Freshness, OptionType, Side } from '../../core/contract';
import { EntryTicket } from './entry-ticket';

type Internals = {
  credit: { set(v: number | null): void };
  lots(): number;
  checks(): { ok: boolean; text: string }[];
  verdict(): string;
  allOk(): boolean;
  legs(): { step: number; verb: string; name: string }[];
  result(): { maxLoss: number; units: number };
  width(): number;
};

describe('EntryTicket', () => {
  const open = (extra = {}, at?: Date) => {
    const r = render(EntryTicket, { decision: decision({ action: Action.ENTER, ...extra }), algoName: 'Trend Rider', visible: true }, [
      fixedClock(at),
    ]);
    return { ...r, i: r.c as unknown as Internals };
  };

  afterEach(() => document.body.querySelectorAll('.p-dialog-mask').forEach((m) => m.remove()));

  it('closes when the dialog asks to', () => {
    const { f, c } = open();
    f.debugElement.query(By.directive(Dialog)).componentInstance.visibleChange.emit(false);
    expect(c.visible()).toBe(false);
  });

  it('lists the hedge first, then the short, ready to copy', () => {
    const { i } = open();
    expect(i.legs()).toEqual([
      { step: 1, verb: 'Buy (hedge)', name: 'NIFTY 29 DEC 24850 PE' },
      { step: 2, verb: 'Sell', name: 'NIFTY 29 DEC 25050 PE' },
    ]);
    expect(text(document.body)).toContain('Entry ticket · Trend Rider');
  });

  it('passes every check on an entry day with a good credit', () => {
    const { i, f } = open();
    i.credit.set(14.5);
    f.detectChanges();
    expect(i.allOk()).toBe(true);
    expect(i.verdict()).toContain('All checks pass');
    expect(i.result().maxLoss).toBeCloseTo((200 - 14.5) * C.DEFAULT_LOTS * C.LOT_SIZE);
  });

  it('blocks entry until a credit is typed, and when it is too small', () => {
    const { i } = open();
    expect(i.allOk()).toBe(false);
    expect(i.verdict()).toBe(`Do not enter: credit is at least ${C.MIN_CREDIT_POINTS} points is not true.`);
    i.credit.set(C.MIN_CREDIT_POINTS - 0.5);
    expect(i.allOk()).toBe(false);
  });

  it('names the first failing check', () => {
    const { i } = open({ action: Action.NO_ENTRY, freshness: Freshness.STALE }, new Date('2026-12-22T05:00:00Z'));
    i.credit.set(20);
    expect(i.checks().map((c) => c.ok)).toEqual([false, false, false, true]);
    expect(i.verdict()).toContain('the algo says enter today');
  });

  it('takes lots and credit from the form controls', () => {
    const { f, i } = open();
    const [slider, credit] = f.debugElement.queryAll(By.directive(NgModel)).map((d) => d.injector.get(NgModel));
    slider.update.emit(40);
    credit.update.emit(12);
    expect(i.lots()).toBe(40);
    expect(i.allOk()).toBe(true);
  });

  it('keeps lots between 1 and the default size', () => {
    const { c, i } = open();
    c.setLots(500);
    expect(i.lots()).toBe(C.DEFAULT_LOTS);
    c.setLots(0);
    expect(i.lots()).toBe(1);
    c.setLots(null);
    expect(i.lots()).toBe(1);
    c.setLots(12.6);
    expect(i.lots()).toBe(13);
    expect(i.result().units).toBe(13 * C.LOT_SIZE);
  });

  it('uses the default width and shows a note when there are no strikes', () => {
    const { i } = open({ legs: [] });
    expect(i.width()).toBe(C.SPREAD_WIDTH_POINTS);
    expect(text(document.body)).toContain('No strikes today.');
  });

  it('labels call legs too', () => {
    const { i } = open({
      legs: [
        { side: Side.BUY, strike: 26200, option: OptionType.CALL },
        { side: Side.SELL, strike: 26000, option: OptionType.CALL },
      ],
    });
    expect(i.legs()[1].name).toBe('NIFTY 29 DEC 26000 CE');
  });
});
