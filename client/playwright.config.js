import os from 'node:os'
import path from 'node:path'
import { defineConfig } from '@playwright/test'

const db = path.join(os.tmpdir(), `expense-e2e-${process.pid}.db`)

export default defineConfig({
  testDir: './e2e',
  workers: 1,
  use: { baseURL: 'http://127.0.0.1:4173', screenshot: 'only-on-failure' },
  webServer: [
    {
      command: 'python -m uvicorn main:app --port 8000',
      cwd: '../server',
      url: 'http://127.0.0.1:8000/health',
      env: { CORRECTIONS_DB: db },
    },
    { command: 'npm run preview -- --host 127.0.0.1 --port 4173', url: 'http://127.0.0.1:4173' },
  ],
})
