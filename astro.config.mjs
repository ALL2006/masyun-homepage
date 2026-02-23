import { defineConfig } from 'astro/config';
import tailwind from '@astrojs/tailwind';
import pagefind from '@astrojs/pagefind';

// https://astro.build/config
export default defineConfig({
  site: 'https://www.masyun.site',
  integrations: [
    tailwind(),
    pagefind({
      ui: {
        showImages: false,
      },
    }),
  ],
  output: 'static',
  build: {
    assets: 'assets'
  }
});
