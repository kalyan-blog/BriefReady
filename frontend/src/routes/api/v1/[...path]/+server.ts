import * as env from '$app/env/private';
import { error, type RequestHandler } from '@sveltejs/kit';

// Optional same-origin gateway for deployments on unrelated Vercel and Render domains.
const proxy: RequestHandler = async ({ request, url }) => {
  const host = env.API_ORIGIN;
  if (!host) error(503, 'API_ORIGIN is missing');
  const headers = new Headers();
  for (const key of ['origin', 'x-briefready', 'content-type']) {
    const value = request.headers.get(key);
    if (value) headers.set(key, value);
  }
  const cookies = request.headers
    .get('cookie')
    ?.split(';')
    .map((c) => c.trim())
    .filter((c) => /^br_(access|refresh)=/.test(c));
  if (cookies?.length) headers.set('cookie', cookies.join('; '));
  const response = await fetch(new URL(host).origin + url.pathname + url.search, {
    method: request.method,
    headers,
    redirect: 'error',
    body: request.method === 'GET' ? undefined : await request.arrayBuffer()
  });
  const out = new Headers({
    'content-type': 'application/json',
    'cache-control': 'no-store',
    'x-content-type-options': 'nosniff'
  });
  for (const cookie of response.headers.getSetCookie()) out.append('set-cookie', cookie);
  return new Response(response.body, { status: response.status, headers: out });
};
export { proxy as GET, proxy as POST, proxy as PUT, proxy as DELETE };
