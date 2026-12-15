import { defineConfig } from 'astro/config';
import { fileURLToPath } from 'node:url';

export default defineConfig({
  site: process.env.SITE_URL || process.env.CF_PAGES_URL || 'http://localhost:4321',
  output: 'static',
  trailingSlash: 'always',
  vite: {
    // Keep source paths stable after Astro bundles modules for prerendering.
    define: { __COLLECTION_ROOT__: JSON.stringify(fileURLToPath(new URL('../', import.meta.url))) },
  },
});
