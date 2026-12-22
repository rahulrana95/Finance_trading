import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { C } from './contract';
import { csrfInterceptor } from './csrf.interceptor';

describe('csrfInterceptor', () => {
  let http: HttpClient;
  let ctl: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(withInterceptors([csrfInterceptor])), provideHttpClientTesting()],
    });
    http = TestBed.inject(HttpClient);
    ctl = TestBed.inject(HttpTestingController);
  });

  it('adds the header to writes', () => {
    http.post('/api/x', {}).subscribe();
    http.delete('/api/x').subscribe();
    for (const r of ctl.match('/api/x')) {
      expect(r.request.headers.get(C.CSRF_HEADER)).toBe('1');
      r.flush({});
    }
  });

  it('leaves reads alone', () => {
    http.get('/api/x').subscribe();
    const r = ctl.expectOne('/api/x');
    expect(r.request.headers.has(C.CSRF_HEADER)).toBe(false);
    r.flush({});
  });
});
