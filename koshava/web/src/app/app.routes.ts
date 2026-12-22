import { Routes } from '@angular/router';

import { signedInGuard, signedOutGuard } from './core/auth.guard';

export const routes: Routes = [
  {
    path: '',
    pathMatch: 'full',
    title: 'Koshava · Know by 3:20 if today is a trade',
    loadComponent: () => import('./features/landing/landing').then((m) => m.Landing),
  },
  {
    path: 'signin',
    title: 'Sign in · Koshava',
    canMatch: [signedOutGuard],
    loadComponent: () => import('./features/signin/signin').then((m) => m.SignIn),
  },
  {
    path: 'algos',
    canMatch: [signedInGuard],
    loadComponent: () => import('./features/shell/shell').then((m) => m.Shell),
    children: [
      {
        path: ':id',
        title: 'Algos · Koshava',
        loadComponent: () => import('./features/algos/algo-detail').then((m) => m.AlgoDetailPage),
      },
      {
        path: '',
        title: 'Algos · Koshava',
        loadComponent: () => import('./features/algos/algo-index').then((m) => m.AlgoIndex),
      },
    ],
  },
  { path: '**', redirectTo: '' },
];
