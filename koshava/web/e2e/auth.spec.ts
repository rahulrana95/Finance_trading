import { expect, test } from '@playwright/test';

import { NOW, signIn } from './support';

test.describe('sign-in and session', () => {
  test('the landing page leads to sign-in', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('heading', { level: 1 })).toContainText('whether today is a trade');
    await page.getByRole('link', { name: 'Continue with Google' }).click();
    await expect(page).toHaveURL(/\/signin$/);
    await expect(page.getByRole('heading', { name: 'Sign in' })).toBeVisible();
    await expect(page.getByText('30 days from your last visit')).toBeVisible();
  });

  test('app pages send a signed-out visitor to sign-in', async ({ page }) => {
    await page.goto('/algos/trend-rider');
    await expect(page).toHaveURL(/\/signin$/);
  });

  test('the API refuses writes without the custom header and strangers', async ({ request }) => {
    const noHeader = await request.post('/api/auth/google', { data: { credential: 'good:owner@example.com' } });
    expect(noHeader.status()).toBe(403);
    const stranger = await request.post('/api/auth/google', {
      data: { credential: 'good:stranger@example.com' },
      headers: { 'X-Koshava': '1' },
    });
    expect(stranger.status()).toBe(403);
    expect((await request.get('/api/algos')).status()).toBe(401);
  });

  test('the session cookie is httpOnly, lasts 30 days, and sign-out ends it', async ({ page, context }) => {
    await signIn(page);
    const cookie = (await context.cookies()).find((c) => c.name === 'koshava_session')!;
    expect(cookie.httpOnly).toBe(true);
    expect(cookie.sameSite).toBe('Lax');
    const days = (cookie.expires * 1000 - Date.now()) / 86_400_000;
    expect(days).toBeGreaterThan(29);
    expect(days).toBeLessThan(31);

    await page.goto('/algos/trend-rider');
    await page.getByRole('button', { name: /^Account/ }).click();
    await page.getByRole('menuitem', { name: 'Sign out' }).click();
    await expect(page).toHaveURL(/\/$/);
    await page.goto('/algos');
    await expect(page).toHaveURL(/\/signin$/);
  });

  test('a signed-in visitor skips the sign-in page', async ({ page }) => {
    await signIn(page);
    await page.goto('/signin');
    await expect(page).toHaveURL(/\/algos/);
    expect(NOW).toBeTruthy();
  });
});
