import { inject } from '@angular/core';
import { CanMatchFn, Router } from '@angular/router';
import { map } from 'rxjs';

import { AuthService } from './auth.service';

export const SIGN_IN_PATH = '/signin';
export const HOME_PATH = '/algos';

/** App pages need a session; otherwise go to sign-in. */
export const signedInGuard: CanMatchFn = () => {
  const router = inject(Router);
  return inject(AuthService)
    .check()
    .pipe(map((ok) => ok || router.parseUrl(SIGN_IN_PATH)));
};

/** The sign-in page sends people who are already signed in straight to the app. */
export const signedOutGuard: CanMatchFn = () => {
  const router = inject(Router);
  return inject(AuthService)
    .check()
    .pipe(map((ok) => (ok ? router.parseUrl(HOME_PATH) : true)));
};
