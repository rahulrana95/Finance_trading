import { provideHttpClient, withFetch, withInterceptors } from '@angular/common/http';
import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideRouter, withComponentInputBinding, withInMemoryScrolling } from '@angular/router';
import { providePrimeNG } from 'primeng/config';

import { routes } from './app.routes';
import { csrfInterceptor } from './core/csrf.interceptor';
import { sessionInterceptor } from './core/session.interceptor';
import { DARK_CLASS } from './core/theme.service';
import { KoshavaPreset } from './theme';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideRouter(routes, withComponentInputBinding(), withInMemoryScrolling({ anchorScrolling: 'enabled' })),
    provideHttpClient(withFetch(), withInterceptors([csrfInterceptor, sessionInterceptor])),
    providePrimeNG({
      ripple: false,
      theme: { preset: KoshavaPreset, options: { darkModeSelector: `.${DARK_CLASS}` } },
    }),
  ],
};
