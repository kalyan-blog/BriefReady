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
    throw new ApiError(
      response.status,
      typeof problem?.detail === 'string'
        ? problem.detail
        : 'The service could not complete this request.'
    );
  }
  return response.status === 204 ? (undefined as T) : await response.json();
}
