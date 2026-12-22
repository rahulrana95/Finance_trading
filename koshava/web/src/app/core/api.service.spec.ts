import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { ApiService } from './api.service';

describe('ApiService', () => {
  let api: ApiService;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    api = TestBed.inject(ApiService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('calls each endpoint with the right method', () => {
    const calls: [() => void, string, string, unknown][] = [
      [() => api.config().subscribe(), 'GET', '/api/config', null],
      [() => api.me().subscribe(), 'GET', '/api/me', null],
      [() => api.signIn('tok').subscribe(), 'POST', '/api/auth/google', { credential: 'tok' }],
      [() => api.signOut().subscribe(), 'POST', '/api/auth/logout', null],
      [() => api.algos().subscribe(), 'GET', '/api/algos', null],
      [() => api.algo('a/b').subscribe(), 'GET', '/api/algos/a%2Fb', null],
    ];
    for (const [call, method, url, body] of calls) {
      call();
      const req = http.expectOne(url);
      expect(req.request.method).toBe(method);
      expect(req.request.body).toEqual(body);
      req.flush({});
    }
  });
});
