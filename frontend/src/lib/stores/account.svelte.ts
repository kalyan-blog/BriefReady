import type { User } from '#lib/types/index.ts';
export const account = $state<{ user: User | null }>({ user: null });
