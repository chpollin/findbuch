// Relative base, so the same build runs from a local server and from a subpath of a static host.
import { defineConfig } from 'vite';

export default defineConfig({
  base: './',
  build: { target: 'es2022', chunkSizeWarningLimit: 900 },
});
