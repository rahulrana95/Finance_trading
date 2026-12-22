import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';

import { API } from './api.service';
import { SIGN_IN_PATH } from './auth.guard';
import { AuthService } from './auth.service';

const UNAUTHORIZED = 401;
/** Calls whose 401 is an answer, not an expired session. */
const OWN_401 = [`${API}/me`, `${API}/auth/`];

/** When the session ends mid-use (idle 30 days, removed from the invite list), go to sign-in. */
export const sessionInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  return next(req).pipe(
    catchError((err: unknown) => {
      const expired =
        err instanceof HttpErrorResponse &&
        err.status === UNAUTHORIZED &&
        !OWN_401.some((p) => req.url.startsWith(p));
      if (expired) {
        auth.me.set(null);
        void router.navigateByUrl(SIGN_IN_PATH);
      }
      return throwError(() => err);
    }),
  );
};
