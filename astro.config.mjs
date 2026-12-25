import { defineConfig } from 'astro/config';

// The public address. Change it here when a custom domain is added.
const host = 'spare-accent.vercel.app';

export default defineConfig({
  site: `https://${host}`,
  trailingSlash: 'never',
  build: { format: 'file' },
  // Keep scripts in files, so the CSP can refuse inline ones.
  vite: { build: { assetsInlineLimit: 0 } },
});
