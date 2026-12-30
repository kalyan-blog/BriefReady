import adapter from '@sveltejs/adapter-vercel';

// Vercel packages on Linux. Plain Windows builds produce SvelteKit's preview output
// without requiring Developer Mode or permission to create symbolic links.
const packageForVercel = process.platform !== 'win32' || !!process.env.VERCEL;
export default {
  adapter: packageForVercel ? adapter({ runtime: 'nodejs24.x', maxDuration: 150 }) : undefined
};
