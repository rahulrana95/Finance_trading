import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { firstValueFrom } from 'rxjs';

import { AuthService, SIGN_IN_ERRORS, SIGN_IN_FALLBACK } from './auth.service';

describe('AuthService', () => {
  let auth: AuthService;
  let http: HttpTestingController;
  const me = { email: 'a@x.com', mode: 'paper' as const };

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    auth = TestBed.inject(AuthService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('asks the server once, then reuses the answer', async () => {
    const first = firstValueFrom(auth.check());
    http.expectOne('/api/me').flush(me);
    expect(await first).toBe(true);
    expect(auth.signedIn()).toBe(true);
    expect(await firstValueFrom(auth.check())).toBe(true);
  });

  it('treats a failed check as signed out, and remembers that', async () => {
    const first = firstValueFrom(auth.check());
    http.expectOne('/api/me').flush({}, { status: 401, statusText: 'x' });
    expect(await first).toBe(false);
    expect(auth.me()).toBeNull();
    expect(await firstValueFrom(auth.check())).toBe(false);
  });

  it('signs in and stores who it is', async () => {
    const result = auth.signIn('tok');
    http.expectOne('/api/auth/google').flush(me);
    expect(await result).toBeNull();
    expect(auth.me()).toEqual(me);
  });

  for (const status of [401, 403, 503]) {
    it(`explains a ${status} in plain words`, async () => {
      const result = auth.signIn('tok');
      http.expectOne('/api/auth/google').flush({}, { status, statusText: 'x' });
      expect(await result).toBe(SIGN_IN_ERRORS[status]);
    });
  }

  it('falls back to a generic message for anything else', async () => {
    const result = auth.signIn('tok');
    http.expectOne('/api/auth/google').error(new ProgressEvent('error'));
    expect(await result).toBe(SIGN_IN_FALLBACK);
    const r2 = auth.signIn('tok');
    http.expectOne('/api/auth/google').flush({}, { status: 500, statusText: 'x' });
    expect(await r2).toBe(SIGN_IN_FALLBACK);
  });

  it('falls back when the error is not an HTTP error', async () => {
    const api = (auth as unknown as { api: { signIn: () => never } }).api;
    vi.spyOn(api, 'signIn').mockImplementation(() => {
      throw new Error('boom');
    });
    expect(await auth.signIn('tok')).toBe(SIGN_IN_FALLBACK);
  });

  it('signs out even when the server call fails', async () => {
    auth.me.set(me);
    const done = auth.signOut();
    http.expectOne('/api/auth/logout').flush(null);
    await done;
    expect(auth.me()).toBeNull();

    auth.me.set(me);
    const failing = auth.signOut();
    http.expectOne('/api/auth/logout').flush({}, { status: 500, statusText: 'x' });
    await expect(failing).rejects.toBeTruthy();
    expect(auth.me()).toBeNull();
  });
});
