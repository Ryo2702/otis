import { chromium, expect } from '@playwright/test';
import { mkdir } from 'node:fs/promises';
import { REACTIONS } from '../src/config.js';

const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium',
  headless: true,
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--enable-unsafe-swiftshader'],
});
await mkdir('test-results', { recursive: true });
const errors = [];
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(process.env.BASE_URL || 'http://127.0.0.1:5173');
  await expect(page.locator('.otis-stage')).toHaveAttribute('data-ready', 'true', { timeout: 120000 });
  await expect(page.locator('.speech-bubble')).toHaveAttribute('data-current', 'OTIS_IDLE');
  await page.screenshot({ path: 'test-results/desktop.png', fullPage: true });
  for (const reaction of REACTIONS) {
    await page.locator(`[data-action="${reaction.name}"].action-button`).click();
    await expect(page.locator('.speech-bubble')).toHaveAttribute('data-current', reaction.name);
    await expect(page.locator('.speech-bubble')).toHaveAttribute('data-current', 'OTIS_IDLE', { timeout: 12000 });
  }
  await page.getByRole('button', { name: 'Poke OTIS’s mouth — tongue out' }).click();
  await expect(page.locator('.speech-bubble')).toHaveAttribute('data-current', 'OTIS_TONGUE_OUT');
  await page.getByRole('button', { name: 'Poke OTIS’s body — jiggle' }).click();
  await expect(page.locator('.speech-bubble')).toHaveAttribute('data-current', 'OTIS_BODY_JIGGLE');
  await page.getByRole('button', { name: 'Buy $OTIS — coming soon', exact: true }).first().click();
  await expect(page.locator('.notice')).toContainText('not announced');
  await page.getByRole('button', { name: 'Dismiss notification' }).click();
  await page.getByRole('button', { name: 'Pause idle', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Resume idle' })).toHaveAttribute('aria-pressed', 'true');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: 'test-results/mobile.png', fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.reload();
  await expect(page.getByRole('button', { name: 'Resume idle' })).toBeVisible();
  expect(errors).toEqual([]);
  console.log('Passed: desktop/mobile layout, all clips, mouth/body hotspots, idle return, launch placeholders, motion control.');
} finally { await browser.close(); }
