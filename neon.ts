import { defineConfig } from "@neon/config/v1";

export default defineConfig({
  preview: { realtime: true },
  auth: true,
  aiGateway: true,
  functions: {
    "projectfeed": {
      name: "BriefReady project updates",
      source: "./project-feed.ts",
      // Realtime is provisioned by the initial deploy. Bind its secret after env pull.
      env: process.env.NEON_REALTIME_SECRET
        ? { NEON_REALTIME_SECRET: { value: process.env.NEON_REALTIME_SECRET, required: true } }
        : {}
    }
  }
});
