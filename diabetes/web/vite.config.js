import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// saat pengembangan, permintaan /api dan /grafik diteruskan ke FastAPI (uvicorn di port 8000)
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: { '/api': 'http://localhost:8000', '/grafik': 'http://localhost:8000' },
  },
})
