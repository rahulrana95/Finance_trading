import { HttpTestingController } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Router } from '@angular/router';

import { render, text } from '../../../testing/render';
import { AuthService } from '../../core/auth.service';
import { GoogleIdentityService } from '../../core/google-identity.service';
import { GOOGLE_DOWN, NOT_SET_UP, SignIn } from './signin';

describe('SignIn', () => {
  const google = { renderButton: vi.fn() };
  const auth = { signIn: vi.fn() };

  async function page(config: object | 'fail') {
    const r = render(SignIn, {}, [
      { provide: GoogleIdentityService, useValue: google },
      { provide: AuthService, useValue: auth },
    ]);
    const http = TestBed.inject(HttpTestingController);
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigateByUrl').mockResolvedValue(true);
    const req = http.match('/api/config');
    for (const q of req) {
      if (config === 'fail') {
        q.flush({}, { status: 500, statusText: 'x' });
      } else {
        q.flush(config);
      }
    }
    await r.c.started;
    r.f.detectChanges();
    return { ...r, navigate };
  }

  beforeEach(() => {
    google.renderButton.mockReset().mockResolvedValue(undefined);
    auth.signIn.mockReset();
  });

  it('draws the Google button and shows the session facts', async () => {
    const { el } = await page({ googleClientId: 'cid', mode: 'paper' });
    expect(google.renderButton).toHaveBeenCalledWith(expect.any(HTMLElement), 'cid', expect.any(Function), false);
    expect(el.querySelector('.gbtn')!.classList.contains('hidden')).toBe(false);
    expect(el.querySelector('.placeholder')).toBeNull();
    expect(text(el)).toContain('30 days');
  });

  it('says when sign-in is not set up', async () => {
    const { el } = await page({ googleClientId: '', mode: 'paper' });
    expect(text(el)).toContain(NOT_SET_UP);
    expect(google.renderButton).not.toHaveBeenCalled();
  });

  it('says when Google or the server cannot be reached', async () => {
    expect(text((await page('fail')).el)).toContain(GOOGLE_DOWN);
    google.renderButton.mockRejectedValue(new Error('x'));
    expect(text((await page({ googleClientId: 'cid', mode: 'paper' })).el)).toContain(GOOGLE_DOWN);
  });

  it('goes to the app after a good sign-in', async () => {
    auth.signIn.mockResolvedValue(null);
    const { c, navigate } = await page({ googleClientId: 'cid', mode: 'paper' });
    const onCredential = google.renderButton.mock.calls[0][2] as (c: string) => void;
    onCredential('tok');
    await vi.waitFor(() => expect(navigate).toHaveBeenCalledWith('/algos'));
    expect(auth.signIn).toHaveBeenCalledWith('tok');
    expect((c as unknown as { busy(): boolean }).busy()).toBe(false);
  });

  it('shows the reason when sign-in is refused', async () => {
    auth.signIn.mockResolvedValue('This Google account is not invited.');
    const { c, el, f, navigate } = await page({ googleClientId: 'cid', mode: 'paper' });
    await c.finish('tok');
    f.detectChanges();
    expect(el.querySelector('[role=alert]')!.textContent).toContain('not invited');
    expect(navigate).not.toHaveBeenCalled();
  });

  it('shows a busy note while signing in', async () => {
    let release!: (v: string | null) => void;
    auth.signIn.mockReturnValue(new Promise((r) => (release = r)));
    const { c, el, f } = await page({ googleClientId: 'cid', mode: 'paper' });
    const done = c.finish('tok');
    f.detectChanges();
    expect(text(el)).toContain('Signing you in');
    release('nope');
    await done;
  });
});
