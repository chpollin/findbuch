// Relative base, so the same build runs from a local server and from a subpath of a static host. The shared design
// tokens and the generated role words live in ../design, outside the viewer, so the dev server is allowed to serve
// that folder; the build inlines both, so dist/ stays self-contained.
import { fileURLToPath } from 'node:url';
import { defineConfig, searchForWorkspaceRoot } from 'vite';

export default defineConfig({
  base: './',
  server: {
    fs: {
      deny: [
        '.env',
        '.env.*',
        '*.{crt,pem}',
        '**/.git/**',
        '**/tests/fixtures/**',
        '**/viewer/local/**',
        '**/design-book/**',
      ],
      allow: [searchForWorkspaceRoot(process.cwd()), fileURLToPath(new URL('../design', import.meta.url))],
    },
  },
  build: { target: 'es2022' },
});
