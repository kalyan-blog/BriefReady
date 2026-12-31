import { api } from './client';
import type { User } from '#lib/types/index.ts';
export type DemoLogin = { email: string; password: string };
export const demoLogin = () => api<DemoLogin | null>('/auth/demo');
export const me = () => api<User>('/auth/me');
export const logout = () => api<void>('/auth/logout', 'POST');
export const authenticate = (mode: string, body: unknown) => api<User>('/auth/' + mode, 'POST', body);
export const requestReset = (email: string) =>
  api<{ message: string; method: string; delivery: string }>('/auth/forgot-password', 'POST', {
    email
  });
export const confirmReset = (email: string, otp: string, new_password: string) =>
  api<void>('/auth/reset-password', 'POST', { email, otp, new_password });
export const profile = (name: string, show_evidence: boolean) =>
  api<User>('/auth/me', 'PUT', { name, show_evidence });
export const password = (current_password: string, new_password: string) =>
  api<void>('/auth/password', 'POST', { current_password, new_password });
