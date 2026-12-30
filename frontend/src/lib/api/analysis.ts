import { api } from './client';
import type { Approval, Usage } from '#lib/types/index.ts';
export const analyze = (original_request: string) =>
  api<Approval>('/analyze', 'POST', { original_request });
export const usage = () => api<Usage>('/usage');
export const limits = () => api<{ max_request_length: number }>('/health');
