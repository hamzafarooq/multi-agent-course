// @ts-check
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import tailwindcss from '@tailwindcss/vite';

// The guide imports the lab's real files (and the course repo's workflow) at
// build time, so it always shows the code that is deployed. Allow Vite to read
// up to the repo root during `astro dev`.
export default defineConfig({
  integrations: [react()],
  vite: {
    plugins: [tailwindcss()],
    server: { fs: { allow: ['../../..'] } },
  },
});
