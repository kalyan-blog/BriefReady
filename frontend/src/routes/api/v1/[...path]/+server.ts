import * as env from '$app/env/private';
import { error, type RequestHandler } from '@sveltejs/kit';

// Same-origin gateway for deployments on unrelated Vercel and Render domains.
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
  let response: Response;
  try {
    response = await fetch(new URL(host).origin + url.pathname + url.search, {
      method: request.method,
      headers,
      redirect: 'error',
      signal: AbortSignal.timeout(65_000),
      body:
        request.method === 'GET' || request.method === 'HEAD'
          ? undefined
          : await request.arrayBuffer()
    });
  } catch {
    return new Response(
      JSON.stringify({
        detail: 'The API server is waking up or temporarily unreachable. Please retry shortly.'
      }),
      {
        status: 503,
        headers: {
          'content-type': 'application/json',
          'cache-control': 'no-store',
          'x-content-type-options': 'nosniff'
        }
      }
    );
  }
  const out = new Headers({
    'cache-control': 'no-store',
    'x-content-type-options': 'nosniff'
  });
  const contentType = response.headers.get('content-type');
  if (contentType) out.set('content-type', contentType);
  for (const cookie of response.headers.getSetCookie()) out.append('set-cookie', cookie);
  const empty = response.status === 204 || response.status === 304 || request.method === 'HEAD';
  return new Response(empty ? null : response.body, { status: response.status, headers: out });
};
export { proxy as GET, proxy as HEAD, proxy as POST, proxy as PUT, proxy as DELETE };
