import { HttpInterceptorFn } from '@angular/common/http';

import { C } from './contract';

const SAFE = new Set(['GET', 'HEAD', 'OPTIONS']);

/** The API refuses writes without this header; other sites cannot send it. */
export const csrfInterceptor: HttpInterceptorFn = (req, next) =>
  next(SAFE.has(req.method) ? req : req.clone({ setHeaders: { [C.CSRF_HEADER]: '1' } }));
