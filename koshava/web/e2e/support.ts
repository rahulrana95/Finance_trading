import { Page, expect } from '@playwright/test';

/** 15:22 IST on Tuesday 22 Dec 2026, two minutes after the fake server's check. */
export const NOW = new Date('2026-12-22T09:52:00Z');
export const OWNER = 'owner@example.com';

/** Signs in through the real API with the fake Google credential, as the GIS button would. */
export async function signIn(page: Page, email = OWNER): Promise<void> {
  await page.clock.setFixedTime(NOW);
  const r = await page.request.post('/api/auth/google', {
    data: { credential: `good:${email}` },
    headers: { 'X-Koshava': '1' },
  });
  expect(r.status()).toBe(200);
}
