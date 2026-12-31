import * as env from '$app/env/public';
const base = (env.PUBLIC_API_BASE_URL || 'http://localhost:8000/api/v1').replace(/\/$/, '');
export class ApiError extends Error {
  constructor(
    public status: number,
    message: string
  ) {
    super(message);
  }
}
let renewal: Promise<Response> | null = null;
export function message(e: unknown) {
  return e instanceof ApiError ? e.message : 'Connection failed. Check your network and try again.';
}
function send(path: string, method: string, body?: unknown) {
  return fetch(base + path, {
    method,
    credentials: 'include',
    headers: { 'X-BriefReady': '1', ...(body ? { 'Content-Type': 'application/json' } : {}) },
    body: body ? JSON.stringify(body) : undefined
  });
}
export async function api<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  let response = await send(path, method, body);
  if (
    response.status === 401 &&
    !['/auth/login', '/auth/register', '/auth/refresh', '/auth/logout'].includes(path)
  ) {
    renewal ??= send('/auth/refresh', 'POST').finally(() => (renewal = null));
    const refreshed = await renewal;
    if (refreshed.ok) response = await send(path, method, body);
    else if (refreshed.status === 401) window.dispatchEvent(new Event('session-ended'));
  }
  if (!response.ok) {
    const problem = await response.json().catch(() => null);
    const fallback =
      response.status === 502 || response.status === 503 || response.status === 504
        ? 'The API server may be starting up (free-tier cold start). Please retry in a few seconds.'
        : 'The service could not complete this request.';
    throw new ApiError(
      response.status,
      typeof problem?.detail === 'string' ? problem.detail : fallback
    );
  }
  return response.status === 204 ? (undefined as T) : await response.json();
}
