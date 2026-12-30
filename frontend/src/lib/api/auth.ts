import { api } from './client';
import type { User } from '#lib/types/index.ts';
export const me = () => api<User>('/auth/me');
export const logout = () => api<void>('/auth/logout', 'POST');
export const authenticate = (mode: string, body: unknown) => api<User>('/auth/' + mode, 'POST', body);
export const profile = (name: string, show_evidence: boolean) =>
  api<User>('/auth/me', 'PUT', { name, show_evidence });
export const password = (current_password: string, new_password: string) =>
  api<void>('/auth/password', 'POST', { current_password, new_password });
