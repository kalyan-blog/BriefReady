import { defineEnvVars } from '@sveltejs/kit/env';
export const variables = defineEnvVars({
  PUBLIC_API_BASE_URL: {
    public: true,
    static: true,
    schema: (value) => value || 'http://localhost:8000/api/v1'
  },
  API_ORIGIN: { schema: (value) => value || undefined }
});
