import { defineConfig } from 'vite';
import { resolve } from 'node:path';
// base './' so the built site works from any folder or link. HMR is off: renders must never be reloaded midway.
export default defineConfig({
  base: './',
  server: { hmr: false },
  build: { target: 'es2022', chunkSizeWarningLimit: 4000, rollupOptions: { input: { index: resolve(__dirname, 'index.html') } } },
});
