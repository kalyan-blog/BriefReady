import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: 'e2e',
  use: { baseURL: 'http://localhost:5173', channel: process.env.CHROME_CHANNEL || undefined },
  webServer: [
    {
      command: 'python -m uvicorn tests.browser_server:app --port 8000',
      cwd: '../backend',
      url: 'http://127.0.0.1:8000/api/v1/health',
      reuseExistingServer: false,
      timeout: 60000
    },
    {
      command: 'npm run preview -- --port 5173 --strictPort',
      env: { API_ORIGIN: 'http://127.0.0.1:8000' },
      url: 'http://localhost:5173',
      reuseExistingServer: false,
      timeout: 60000
    }
  ],
  workers: 1,
  retries: 0
});
