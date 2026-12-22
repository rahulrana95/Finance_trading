import { TestBed } from '@angular/core/testing';
import { Router, UrlTree, provideRouter } from '@angular/router';
import { Observable, firstValueFrom, of } from 'rxjs';

import { HOME_PATH, SIGN_IN_PATH, signedInGuard, signedOutGuard } from './auth.guard';
import { AuthService } from './auth.service';

describe('auth guards', () => {
  let signedIn = false;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideRouter([]), { provide: AuthService, useValue: { check: () => of(signedIn) } }],
    });
  });

  const run = (guard: typeof signedInGuard) =>
    firstValueFrom(
      TestBed.runInInjectionContext(() => guard({}, []) as Observable<boolean | UrlTree>),
    );
  const url = (v: boolean | UrlTree) => (v instanceof UrlTree ? TestBed.inject(Router).serializeUrl(v) : v);

  it('lets a signed-in person into the app and away from sign-in', async () => {
    signedIn = true;
    expect(await run(signedInGuard)).toBe(true);
    expect(url(await run(signedOutGuard))).toBe(HOME_PATH);
  });

  it('sends a signed-out person to sign-in', async () => {
    signedIn = false;
    expect(url(await run(signedInGuard))).toBe(SIGN_IN_PATH);
    expect(await run(signedOutGuard)).toBe(true);
  });
});
