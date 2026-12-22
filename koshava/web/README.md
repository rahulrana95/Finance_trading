# Koshava web

Angular 21 + PrimeNG 21 (MIT). Standalone components, signals, zoneless, lazy-loaded pages.
Names and numbers come from `../contract/enums.json` (see `src/app/core/contract.ts`).

```bash
npm ci                 # .npmrc sets legacy-peer-deps
npm run build          # dist/web/browser, served by the API
npm run test:cov       # Vitest, 100% statements/branches/functions/lines required
npm run e2e            # Playwright on the real server (../e2e/server.py), needs a build first
```

On a machine with a preinstalled Chromium, set `PW_CHROMIUM=/path/to/chrome` for `npm run e2e`.

PrimeNG is pinned to 21.x on purpose: PrimeNG 22 needs a PrimeUI license key and shows an
"Invalid License" banner without one.
