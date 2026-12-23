import { defineConfig } from 'vite';

// KINGDOM_NO_HMR=1 is used by the shared capture server, so that one agent saving a file
// never reloads a page another agent is taking a screenshot of.
const noHmr = !!(globalThis as { process?: { env: Record<string, string | undefined> } }).process?.env.KINGDOM_NO_HMR;

export default defineConfig({
  base: './',
  server: {
    port: 5173,
    strictPort: true,
    host: '127.0.0.1',
    hmr: noHmr ? false : undefined,
    watch: { ignored: ['**/blender/**', '**/.build/**', '**/shots/**', '**/reviews/**', '**/docs/**'] },
  },
  build: { target: 'es2022', chunkSizeWarningLimit: 2000, assetsInlineLimit: 0 },
  worker: { format: 'es' },
  optimizeDeps: {
    include: [
      'three',
      'three/addons/loaders/GLTFLoader.js',
      'three/addons/loaders/KTX2Loader.js',
      'three/addons/libs/meshopt_decoder.module.js',
      'three/addons/utils/BufferGeometryUtils.js',
      'three-mesh-bvh',
    ],
  },
});
