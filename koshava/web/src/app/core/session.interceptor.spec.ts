import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Router } from '@angular/router';

import { AuthService } from './auth.service';
import { sessionInterceptor } from './session.interceptor';

describe('sessionInterceptor', () => {
  let http: HttpClient;
  let ctl: HttpTestingController;
  let auth: AuthService;
  const navigateByUrl = vi.fn().mockResolvedValue(true);

  beforeEach(() => {
    navigateByUrl.mockClear();
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([sessionInterceptor])),
        provideHttpClientTesting(),
        { provide: Router, useValue: { navigateByUrl } },
      ],
    });
    http = TestBed.inject(HttpClient);
    ctl = TestBed.inject(HttpTestingController);
    auth = TestBed.inject(AuthService);
    auth.me.set({ email: 'a@x.com', mode: 'paper' });
  });

  function call(url: string, status: number): unknown {
    let error: unknown;
    http.get(url).subscribe({ error: (e) => (error = e) });
    ctl.expectOne(url).flush({}, { status, statusText: 'x' });
    return error;
  }

  it('sends an expired session to sign-in and still reports the error', () => {
    expect(call('/api/algos', 401)).toBeTruthy();
    expect(auth.me()).toBeNull();
    expect(navigateByUrl).toHaveBeenCalledWith('/signin');
  });

  it('ignores 401 from the calls that answer who is signed in', () => {
    call('/api/me', 401);
    call('/api/auth/google', 401);
    expect(navigateByUrl).not.toHaveBeenCalled();
    expect(auth.me()).not.toBeNull();
  });

  it('ignores other errors', () => {
    call('/api/algos', 500);
    expect(navigateByUrl).not.toHaveBeenCalled();
  });

  it('ignores errors that are not HTTP errors', () => {
    let seen: unknown;
    http.get('/api/algos').subscribe({ error: (e) => (seen = e) });
    ctl.expectOne('/api/algos').error(new ProgressEvent('error'));
    expect(seen).toBeTruthy();
    expect(navigateByUrl).not.toHaveBeenCalled();
  });
});
