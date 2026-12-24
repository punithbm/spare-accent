import { defineConfig } from 'astro/config';

// On Vercel this is the project's own domain, so links follow a new domain on the next deploy.
const host = process.env.VERCEL_PROJECT_PRODUCTION_URL ?? 'minute-english.vercel.app';

export default defineConfig({
  site: `https://${host}`,
  trailingSlash: 'never',
  build: { format: 'file' },
});
