import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  esbuild: {
    loader: 'jsx',
    include: /src\/.*\.[jt]sx?$/,
    exclude: [],
  },
  optimizeDeps: {
    esbuildOptions: {
      loader: { '.js': 'jsx' },
    },
  },
  server: {
    port: 5173,
    // Allow tunnels (ngrok/cloudflared) to serve the dev app under their own
    // hostname. Required so phones/Macs can reach it over HTTPS — getUserMedia
    // (microphone) only works in a secure context, never over plain LAN http://.
    allowedHosts: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
    // Don't watch build output or stray tooling dirs. A locked/busy file under
    // the watched tree (e.g. a browser profile's GPU cache) can make chokidar
    // throw an unhandled EBUSY error and kill the whole dev server, which shows
    // up as the app rendering once and then going blank.
    watch: {
      ignored: ['**/dist/**', '**/_edge_*/**', '**/.git/**', '**/coverage/**'],
    },
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.js'],
    include: ['src/**/*.{test,spec}.{js,jsx}'],
    css: false,
  },
})
