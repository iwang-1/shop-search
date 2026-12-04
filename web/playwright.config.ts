import { defineConfig } from '@playwright/test'
export default defineConfig({
  testDir: 'e2e', workers: 1,
  webServer: [
    { command: '../.venv/bin/uvicorn shop_search.api:app --app-dir .. --port 8100', url: 'http://localhost:8100/healthz', reuseExistingServer: false },
    { command: 'npx vite', url: 'http://localhost:5175', reuseExistingServer: false },
  ],
  use: { baseURL: 'http://localhost:5175' },
})
