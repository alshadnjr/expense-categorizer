import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/categorize': 'http://localhost:8000',
      '/categorize-csv': 'http://localhost:8000',
      '/health': 'http://localhost:8000',
    }
  }
})
