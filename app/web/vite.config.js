// Configuração do Vite: em desenvolvimento, repassa /api e /results ao servidor Python.
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const python = 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': python, '/results': python },
  },
})
