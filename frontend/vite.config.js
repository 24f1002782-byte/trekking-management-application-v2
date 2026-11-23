import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// Requests that start with /api are forwarded to the Flask backend
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://127.0.0.1:5000'
    }
  }
})
