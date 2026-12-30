import config from './config/svelte.config.js';
import { sveltekit } from '@sveltejs/kit/vite';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vitest/config';
import { svelteTesting } from '@testing-library/svelte/vite';
export default defineConfig({
  plugins: [tailwindcss(), sveltekit(config), ...(process.env.VITEST ? [svelteTesting()] : [])],
  test: { environment: 'jsdom', include: ['src/**/*.test.ts'], setupFiles: ['./src/test-setup.ts'] }
});
