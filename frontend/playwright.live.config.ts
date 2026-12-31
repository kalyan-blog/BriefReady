import { defineConfig } from '@playwright/test';

// Opt in to testing an already running app. Only the disposable demo flow runs here.
process.env.VERIFY_LIVE_FEED = '1';
export default defineConfig({
  testDir: 'e2e',
  testMatch: 'demo.spec.ts',
  use: { baseURL: 'http://localhost:5173', channel: process.env.CHROME_CHANNEL || undefined },
  expect: { timeout: 10000 },
  workers: 1
});
