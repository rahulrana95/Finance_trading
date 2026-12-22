import { defineConfig, devices } from '@playwright/test';

const PORT = 4310;

/**
 * End-to-end tests on the real server (koshava/e2e/server.py) serving the built app.
 * Only Google's token check and the strategy code are faked; see that file.
 * Run `npm run build` first; `npm run e2e` starts the server.
 */
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env['CI'],
  retries: 0,
  reporter: 'list',
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    trace: 'off',
    timezoneId: 'Asia/Kolkata',
    // A machine with a preinstalled Chromium can point at it; otherwise `npx playwright install`.
    launchOptions: process.env['PW_CHROMIUM'] ? { executablePath: process.env['PW_CHROMIUM'] } : {},
  },
  projects: [
    {
      name: 'laptop',
      grepInvert: /@phone/,
      use: { ...devices['Desktop Chrome'], viewport: { width: 1440, height: 900 } },
    },
    { name: 'phone', use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: 'uv run --project ../api python ../e2e/server.py dist/web/browser',
    url: `http://127.0.0.1:${PORT}/api/health`,
    reuseExistingServer: !process.env['CI'],
    env: { KOSHAVA_E2E_PORT: String(PORT) },
  },
});
