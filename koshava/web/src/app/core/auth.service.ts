import { HttpErrorResponse } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Observable, catchError, firstValueFrom, map, of, tap } from 'rxjs';

import { ApiService } from './api.service';
import { Me } from './api.types';

export const SIGN_IN_ERRORS: Record<number, string> = {
  401: 'Google did not confirm that sign-in. Please try again.',
  403: 'This Google account is not invited.',
  503: 'Sign-in is not set up on this server yet.',
};
export const SIGN_IN_FALLBACK = 'Could not sign in. Check your connection and try again.';

/** Who is signed in. `undefined` = not checked yet, `null` = signed out. */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly api = inject(ApiService);
  readonly me = signal<Me | null | undefined>(undefined);
  readonly signedIn = computed(() => !!this.me());

  /** Asks the server once; later calls reuse the answer. */
  check(): Observable<boolean> {
    const known = this.me();
    if (known !== undefined) {
      return of(known !== null);
    }
    return this.api.me().pipe(
      tap((me) => this.me.set(me)),
      map(() => true),
      catchError(() => {
        this.me.set(null);
        return of(false);
      }),
    );
  }

  async signIn(credential: string): Promise<string | null> {
    try {
      this.me.set(await firstValueFrom(this.api.signIn(credential)));
      return null;
    } catch (err) {
      const status = err instanceof HttpErrorResponse ? err.status : 0;
      return SIGN_IN_ERRORS[status] ?? SIGN_IN_FALLBACK;
    }
  }

  async signOut(): Promise<void> {
    try {
      await firstValueFrom(this.api.signOut());
    } finally {
      this.me.set(null);
    }
  }
}
