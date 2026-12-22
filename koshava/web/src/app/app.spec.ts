import { TestBed } from '@angular/core/testing';
import { Route } from '@angular/router';

import { App } from './app';
import { appConfig } from './app.config';
import { routes } from './app.routes';
import { KoshavaPreset } from './theme';

describe('App', () => {
  it('renders the router outlet', () => {
    TestBed.configureTestingModule({ providers: appConfig.providers });
    const f = TestBed.createComponent(App);
    f.detectChanges();
    expect(f.nativeElement.querySelector('router-outlet')).not.toBeNull();
  });

  it('lazy-loads every page', async () => {
    const all: Route[] = routes.flatMap((r) => [r, ...(r.children ?? [])]);
    const loaders = all.filter((r) => r.loadComponent);
    expect(loaders.length).toBe(5);
    for (const r of loaders) {
      expect(await r.loadComponent!()).toBeTruthy();
    }
    expect(routes.at(-1)!.redirectTo).toBe('');
  });

  it('has a theme preset', () => {
    expect(KoshavaPreset).toBeTruthy();
  });
});
