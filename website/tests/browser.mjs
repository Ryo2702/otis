import { chromium, expect } from '@playwright/test';
import { mkdir } from 'node:fs/promises';
import { PerspectiveCamera, Vector3 } from 'three';
import { ACTIONS } from '../src/data/otisActions.js';
import { REGIONS } from '../src/three/interactionRegions.js';
import { frontCamera, CAMERA_TARGET } from '../src/three/cameraFraming.js';
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium', headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage', '--enable-unsafe-swiftshader'] });
await mkdir('test-results', { recursive: true });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(process.env.BASE_URL || 'http://127.0.0.1:5173');
  const current = page.locator('.character-dialogue');
  await expect(page.locator('.character-stage')).toHaveAttribute('data-ready', 'true', { timeout: 120000 });
  await page.getByRole('button', { name: 'Pause automatic motion' }).click();
  await page.screenshot({ path: 'test-results/meet-desktop.png', fullPage: true });
  async function reset() {
    await page.getByRole('button', { name: 'Return to original camera angle' }).click();
    await page.waitForTimeout(750); // Only waits for the camera UI tween; clips use completion state below.
  }
  for (const id of ['mouth', 'eye-left', 'forehead', 'belly', 'foot-left']) {
    await reset();
    const region = REGIONS.find(item => item.id === id);
    const rect = await page.locator('canvas').boundingBox();
    const camera = new PerspectiveCamera(32, rect.width / rect.height, .1, 80);
    camera.position.set(...frontCamera(rect.width, rect.height)); camera.lookAt(...CAMERA_TARGET); camera.updateMatrixWorld();
    const point = new Vector3(...region.center).project(camera);
    await page.mouse.click(rect.x + (point.x + 1) * rect.width / 2, rect.y + (1 - point.y) * rect.height / 2);
    await expect(current).toHaveAttribute('data-current', region.action);
    await expect(current).toHaveAttribute('data-current', 'OTIS_IDLE', { timeout: 15000 });
  }
  const beforeDrag = await page.locator('canvas').screenshot();
  const rect = await page.locator('canvas').boundingBox();
  await page.mouse.move(rect.x + rect.width * .45, rect.y + rect.height * .45);
  await page.mouse.down(); await page.mouse.move(rect.x + rect.width * .70, rect.y + rect.height * .48, { steps: 16 }); await page.mouse.up();
  await expect(current).toHaveAttribute('data-current', 'OTIS_IDLE');
  await page.waitForTimeout(350);
  expect(Buffer.compare(beforeDrag, await page.locator('canvas').screenshot())).not.toBe(0);
  await reset();
  const nav = page.locator('.scene-footer');
  await nav.getByRole('button', { name: 'Annoy OTIS', exact: true }).click();
  await expect(page.locator('.annoy-panel')).toBeVisible();
  for (const action of ACTIONS) {
    await page.locator(`[data-action="${action.name}"]`).click();
    await expect(current).toHaveAttribute('data-current', action.name);
    await expect(current).toHaveAttribute('data-current', 'OTIS_IDLE', { timeout: 15000 });
  }
  await expect(page.locator('.reaction-total strong')).toHaveText('14');
  await nav.getByRole('button', { name: 'His story', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'OTIS was not chosen.' })).toBeVisible();
  await page.getByRole('button', { name: 'Go on, then' }).click();
  await expect(page.getByRole('heading', { name: 'He just sat there.' })).toBeVisible();
  await nav.getByRole('button', { name: '$OTIS', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Buy $OTIS — not announced' })).toBeDisabled();
  await expect(page.getByRole('button', { name: 'Copy contract address' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Enable sound' }).click();
  await expect(page.getByRole('button', { name: 'Mute sound' })).toHaveAttribute('aria-pressed', 'true');
  await page.getByRole('button', { name: 'Mute sound' }).click();
  await page.setViewportSize({ width: 390, height: 844 });
  for (const label of ['Meet OTIS', 'His story', 'Annoy OTIS', '$OTIS']) {
    await nav.getByRole('button', { name: label, exact: true }).click();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.screenshot({ path: `test-results/mobile-${label.replace(/\W+/g, '-')}.png`, fullPage: true });
  }
  await page.emulateMedia({ reducedMotion: 'reduce' }); await page.reload();
  await expect(page.getByRole('button', { name: 'Resume automatic motion' })).toBeVisible();
  expect(errors).toEqual([]);
  const missing = await browser.newPage();
  await missing.route('**/models/OTIS_actions.glb', route => route.fulfill({ status: 404, body: 'Missing model' }));
  await missing.goto(process.env.BASE_URL || 'http://127.0.0.1:5173');
  await expect(missing.getByRole('alert')).toContainText('OTIS could not load', { timeout: 30000 });
  await expect(missing.locator('.action-controls button').first()).toBeDisabled();
  console.log('Passed browser checks: GLB, hits, animation, orbit/reset, counters, story, sound, launch links, mobile layouts, reduced motion, missing asset.');
} finally { await browser.close(); }
