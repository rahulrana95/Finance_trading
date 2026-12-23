import { expect, test } from '@playwright/test';

import { signIn } from './support';

test.describe('algos', () => {
  test.beforeEach(async ({ page }) => signIn(page));

  test('shows every algo with today’s answer', async ({ page, isMobile }) => {
    await page.goto('/algos');
    const list = page.getByRole('complementary', { name: 'Algos' });
    for (const name of ['Trend Rider', 'Swing Pilot', 'Up Pilot', 'Cross Pilot', 'Green Flip', 'Momentum Rider']) {
      await expect(list.getByText(name, { exact: true })).toBeVisible();
    }
    await expect(list.getByRole('link', { name: /Trend Rider/ })).toContainText('Enter');
    await expect(list.getByRole('link', { name: /Cross Pilot/ })).toContainText('No answer');
    await expect(list.getByRole('link', { name: /Up Pilot/ })).toContainText('old data');
    if (!isMobile) {
      // Two panes: the first algo opens beside the list.
      await expect(page).toHaveURL(/\/algos\/trend-rider$/);
    }
  });

  test('Momentum Rider shows the stocks to hold and the next monthly check', async ({ page }) => {
    await page.goto('/algos/momentum-rider');
    const card = page.locator('k-stock-card');
    await expect(card).toContainText('Hold until the monthly check');
    await expect(card.locator('tbody tr')).toHaveCount(2);
    await expect(card.locator('tbody tr').first()).toContainText('ATHERENERG');
    await expect(card).toContainText('31 Dec 2026');
    await expect(page.locator('k-today-card')).toHaveCount(0);
    await expect(page.locator('.kpi', { hasText: 'Worst fall' })).toBeVisible();
    await page.getByRole('tab', { name: /Trades/ }).click();
    const trades = page.locator('k-stock-trades-tab');
    await expect(trades.getByRole('columnheader', { name: 'Entry signal' })).toBeVisible();
    await expect(trades.getByRole('columnheader', { name: 'Exit signal' })).toBeVisible();
    await expect(trades.locator('tbody tr')).toHaveCount(50);
  });

  test('an entry day shows both legs, hedge first, and timing', async ({ page }) => {
    await page.goto('/algos/trend-rider');
    const today = page.locator('k-today-card');
    await expect(today).toContainText('Enter today');
    const legs = today.locator('.leg');
    await expect(legs.nth(0)).toHaveText(/1 · Buy\s*NIFTY 29 DEC 24850 PE/);
    await expect(legs.nth(1)).toHaveText(/2 · Sell\s*NIFTY 29 DEC 25050 PE/);
    await expect(today).toContainText('2 min ago');
    await expect(today).toContainText('29 Dec · 7 days');
  });

  test('walk-forward comes first, then the backtest and its worst trade', async ({ page }) => {
    await page.goto('/algos/trend-rider');
    const kpis = page.locator('.kpi .lbl');
    await expect(kpis.first()).toHaveText('Walk-forward');
    await expect(kpis.nth(1)).toHaveText('Backtest');
    await expect(page.locator('.kpi', { hasText: 'Worst trade' })).toContainText('−₹5.54 L');
    await expect(page.getByRole('img', { name: /Return by year/ })).toBeVisible();
  });

  test('trades, alerts and rules tabs', async ({ page }) => {
    await page.goto('/algos/trend-rider');
    await page.getByRole('tab', { name: /Trades/ }).click();
    await expect(page.locator('tbody tr')).toHaveCount(54);
    await expect(page.getByRole('columnheader', { name: 'Could lose' })).toBeVisible();
    await page.getByRole('tab', { name: /Alerts/ }).click();
    await expect(page.getByText(/Entry signal at 15:20/)).toBeVisible();
    await page.getByRole('tab', { name: 'Rules' }).click();
    await expect(page.getByText('Koshava only suggests')).toBeVisible();
  });

  test('the entry ticket checks the credit before saying go', async ({ page }) => {
    await page.goto('/algos/trend-rider');
    await page.getByRole('button', { name: 'Entry ticket' }).click();
    const dialog = page.getByRole('dialog');
    await expect(dialog).toContainText('Do not enter');
    await dialog.getByLabel('Credit in points').fill('8');
    await dialog.getByLabel('Credit in points').blur();
    await expect(dialog).toContainText('Do not enter: credit is at least 10 points');
    await dialog.getByLabel('Credit in points').fill('14.5');
    await dialog.getByLabel('Credit in points').blur();
    await expect(dialog).toContainText('All checks pass');
    await expect(dialog).toContainText('−₹13,86,613');
  });

  test('stale data and errors never say enter', async ({ page }) => {
    await page.goto('/algos/up-pilot');
    await expect(page.locator('k-today-card')).toContainText('Price data is old');
    await page.goto('/algos/cross-pilot');
    await expect(page.locator('k-today-card')).toContainText('No answer, so no entry');
    await expect(page.getByRole('heading', { name: 'No backtest yet' })).toBeVisible();
  });

  test('an unknown algo says so', async ({ page }) => {
    await page.goto('/algos/nope');
    await expect(page.getByRole('heading', { name: 'No algo with that name' })).toBeVisible();
  });

  test('dark mode is remembered', async ({ page }) => {
    await page.goto('/algos/swing-pilot');
    await page.getByRole('button', { name: 'Use dark theme' }).click();
    await expect(page.locator('html')).toHaveClass(/dark/);
    await page.reload();
    await expect(page.locator('html')).toHaveClass(/dark/);
  });

  test('nothing overflows the screen sideways', async ({ page }) => {
    for (const path of ['/', '/signin', '/algos', '/algos/trend-rider']) {
      await page.goto(path);
      await page.waitForLoadState('networkidle');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(overflow, path).toBeLessThanOrEqual(0);
    }
  });
});

test('phone: list, then detail with a way back @phone', async ({ page }) => {
  await signIn(page);
  await page.goto('/algos');
  await page.getByRole('link', { name: /Swing Pilot/ }).click();
  await expect(page).toHaveURL(/swing-pilot$/);
  await expect(page.getByRole('complementary', { name: 'Algos' })).toBeHidden();
  await page.getByRole('link', { name: '← All algos' }).click();
  await expect(page.getByRole('complementary', { name: 'Algos' })).toBeVisible();
});
