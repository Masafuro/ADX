// @ts-check
import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://arle.cc',
  output: 'static',
  trailingSlash: 'always',
  build: {
    format: 'directory',
  },
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'ja'],
    routing: {
      prefixDefaultLocale: false,
    },
  },
});
