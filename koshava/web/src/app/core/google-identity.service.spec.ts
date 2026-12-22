import { DOCUMENT } from '@angular/common';
import { TestBed } from '@angular/core/testing';

import { GSI_SRC, GoogleId, GoogleIdentityService } from './google-identity.service';

type W = Window & { google?: unknown };

describe('GoogleIdentityService', () => {
  let svc: GoogleIdentityService;
  let doc: Document;
  let fake: GoogleId & { cb?: (r: { credential: string }) => void; opts?: Record<string, string | number> };

  beforeEach(() => {
    TestBed.configureTestingModule({});
    svc = TestBed.inject(GoogleIdentityService);
    doc = TestBed.inject(DOCUMENT);
    delete (window as W).google;
    doc.head.querySelectorAll(`script[src="${GSI_SRC}"]`).forEach((s) => s.remove());
    fake = {
      initialize: vi.fn((c) => (fake.cb = c.callback)),
      renderButton: vi.fn((_p, o) => (fake.opts = o)),
    };
  });

  const script = () => doc.head.querySelector<HTMLScriptElement>(`script[src="${GSI_SRC}"]`)!;

  it('loads the script once and resolves when Google is ready', async () => {
    const a = svc.load();
    const b = svc.load();
    expect(doc.head.querySelectorAll(`script[src="${GSI_SRC}"]`).length).toBe(1);
    (window as W).google = { accounts: { id: fake } };
    script().onload!(new Event('load'));
    expect(await a).toBe(fake);
    expect(await b).toBe(fake);
    expect(await svc.load()).toBe(fake);
  });

  it('rejects when the script loads but Google is missing', async () => {
    const p = svc.load();
    script().onload!(new Event('load'));
    await expect(p).rejects.toThrow('did not load');
  });

  it('rejects when the script cannot be fetched, and tries again next time', async () => {
    const p = svc.load();
    script().onerror!(new Event('error'));
    await expect(p).rejects.toThrow('could not be reached');
    script().remove();
    void svc.load();
    expect(script()).toBeTruthy();
  });

  it('draws the button and passes the credential back', async () => {
    (window as W).google = { accounts: { id: fake } };
    const parent = doc.createElement('div');
    const got: string[] = [];
    await svc.renderButton(parent, 'cid', (c) => got.push(c), true);
    expect(fake.initialize).toHaveBeenCalledWith(expect.objectContaining({ client_id: 'cid', ux_mode: 'popup' }));
    expect(fake.opts?.['theme']).toBe('filled_black');
    expect(fake.opts?.['width']).toBe(380);
    fake.cb!({ credential: 'tok' });
    expect(got).toEqual(['tok']);
  });

  it('uses the light button and the parent width when it has one', async () => {
    (window as W).google = { accounts: { id: fake } };
    const parent = doc.createElement('div');
    Object.defineProperty(parent, 'clientWidth', { value: 320 });
    await svc.renderButton(parent, 'cid', () => undefined, false);
    expect(fake.opts?.['theme']).toBe('outline');
    expect(fake.opts?.['width']).toBe(320);
  });
});
