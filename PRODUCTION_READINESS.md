# Production readiness • BriefReady AI

**31 December 2026 · Conditional release for a personal-account demonstration.** The public website can take a real request from registration through a saved, editable brief. Managed sign-in, the optional demo, recovery email and cross-tab updates still need hosted verification.

[Website](https://brief-ready-iota-indol.vercel.app) · [Direct health](https://briefready-j36w.onrender.com/api/v1/health) · [Proxy health](https://brief-ready-iota-indol.vercel.app/api/v1/health) · [GitHub](https://github.com/kalyan-blog/BriefReady) · [Test record](DEMO_VERIFICATION.md)

## Deployment evidence

| Component | Observed result |
| --- | --- |
| Vercel | Production alias `brief-ready-iota-indol.vercel.app` resolves to project `brief-ready`, root `frontend`, main branch of `kalyan-blog/BriefReady`. Baseline `a2ba229` was READY on Hobby. [Release deployment](https://vercel.com/kalyan-blogs-projects/brief-ready/DBMmQ9tEJWLNa3kjNFBYFj1HapEW) was READY on `6225459`, confirmed through the production alias. |
| Render | [Direct API](https://briefready-j36w.onrender.com/api/v1/health) returned HTTP 200, `status=ok` and `ai_configured=true`. The endpoint runs `SELECT 1`. Health reported revision `6225459e4349` on the deployed API. |
| Same-origin proxy | [Vercel API](https://brief-ready-iota-indol.vercel.app/api/v1/health) returned 200 with the same model, provider and status. The browser sent authenticated API traffic to the website origin. The proxy also reported `6225459e4349`. |
| GitHub Actions | [Baseline run](https://github.com/kalyan-blog/BriefReady/actions/runs/52943859971) passed. [Release run 52954425237](https://github.com/kalyan-blog/BriefReady/actions/runs/52954425237) passed the PostgreSQL, frontend, build and isolated browser checks for `6225459`. |
| Neon PostgreSQL | Direct, owner-scoped queries on the production branch matched data saved through the public app. Reload and history checks passed. |
| Gemini | Live `gemini-3.5-flash-lite` via the direct provider. Three uncached runs passed before and after the fix. A repeated request reused a preview. Neon AI Gateway was outside this production path and is **NOT TESTED** here. |

Release evidence refers to the listed code revision. The latest documentation push can trigger a separate [Actions run](https://github.com/kalyan-blog/BriefReady/actions/workflows/ci.yml). Health reports the first 12 characters of a valid [Render commit](https://render.com/docs/environment-variables) when available. Do not infer a deployment revision from HTTP 200 alone.

## Configuration audit

- Verified the production project through the authenticated Vercel CLI using the live alias. The ignored local CLI link pointed to [a different Vercel project](https://vercel.com/kalyan-blogs-projects/briefready-ai/2Csu78DshWkgnVS8Qg2qoPCB8Rhr), `briefready-ai`. Its build ran from the repository root and failed with exit 127. It does not serve the submitted URL and was left unchanged. Scope environment operations explicitly to `brief-ready`.
- `PUBLIC_API_BASE_URL` matched `/api/v1`. `API_ORIGIN` was present and marked sensitive. Its literal value is **NOT TESTED**. Both health checks, login cookies and writes to the expected Neon database verified the effective routing. The intended backend is `https://briefready-j36w.onrender.com`.
- Vercel also listed `DATABASE_URL` and `DATABASE_URL_UNPOOLED` as encrypted production variables. The frontend does not require them. Their contents are **NOT TESTED**. Review any integration ownership before pruning them.
- The direct API allowed the exact frontend origin. The hosted Neon Auth domain list was missing `https://brief-ready-iota-indol.vercel.app`. Added it to the production branch, read it back and retained the prior origin.
- Render's management connection required reauthentication. Private environment values, build logs, active billing settings and the dashboard deployment record are **NOT TESTED**. Public behavior below is measured independently.

## Release checks

| Area | Result | Production evidence |
| --- | --- | --- |
| Account and session | PASS | Two registrations, password login and change, profile persistence, session revocation and protected redirects |
| Access control | PASS | Wrong origin and missing request header rejected. Another account could neither read nor edit the test project |
| Analysis and saved work | PASS with review | Three distinct Gemini responses, matched source spans, project approvals, edits, reanalysis, history and QA-only deletion |
| One-click login | BLOCKED | Direct and proxied `GET /api/v1/auth/demo` returned 200 with null. No demo button was presented. Public visitor session **NOT TESTED** |
| Neon Auth | BLOCKED | New registration created an app-managed Argon2 hash and no corresponding managed user. Managed registration and login **NOT TESTED** on Render |
| Recovery | FAIL | `POST /api/v1/auth/forgot-password` returned 501. Delivery, OTP validation and end-to-end recovery **NOT TESTED** |
| Function and Realtime | BLOCKED | Authenticated `GET /api/v1/project-feed` returned 200 with `enabled=false`. Hosted Function invocation and cross-tab delivery **NOT TESTED** |
| Responsiveness | PASS in Chrome | Three widths, no document overflow on the inspected pages. Physical devices, Safari and Firefox **NOT TESTED** |

A separate local app connected to live Neon passed the demo, signed Function and second-tab update test. That control demonstrates that the services work together with the local configuration. See [demo verification](DEMO_VERIFICATION.md) for details.

## Performance

Individual elapsed times from one client. Network and provider latency are included. No load generator or keep-alive monitor was used.

| Measurement | Result |
| --- | --- |
| Initial direct health / repeat | 653 ms / 368 ms |
| Initial same-origin health | 1,025 ms |
| Landing load at mobile / tablet / desktop widths | 1,227 / 806 / 754 ms |
| Landing time to first byte, same order | 171 / 174 / 182 ms |
| Register to dashboard / login to dashboard | 3,394 / 1,973 ms |
| Initial three uncached Gemini previews | 2,969–3,544 ms |
| Release retest, same three inputs | 3,512–4,988 ms |
| Render idle experiment | After 975 seconds without test traffic, direct health took 26.012 s, the next direct request took 489 ms and the subsequent proxy request took 1.749 s. All returned 200. |

[Render Free](https://render.com/docs/free) may spin down after 15 minutes without inbound traffic. The observed delay is consistent with a cold start. The exact sleep and resume events are **NOT TESTED** in provider logs. Allow time for one health check before a live presentation. Sustained load, percentiles and concurrency limits are **NOT TESTED**.

## Remaining work

1. Reconnect the Render management integration for the service serving `https://briefready-j36w.onrender.com`. Keep the existing database, signing key, Gemini configuration and free plan. Confirm `FRONTEND_URL` equals `https://brief-ready-iota-indol.vercel.app`.
2. Compare the Render backend settings with the working private Neon environment. Check `NEON_AUTH_BASE_URL`, `NEON_REALTIME_URL`, `NEON_REALTIME_SECRET`, `NEON_BRANCH_ID` and `NEON_FUNCTION_HOST_SUFFIX`. Use the existing demo identity and backend-only `DEMO_EMAIL`, `DEMO_PUBLIC_PASSWORD` and `DEMO_NEON_PASSWORD` settings. Do not place provider secrets in the frontend, a commit or a screenshot.
3. Redeploy and match the release revision on both health endpoints. Verify the existing local login still works. Register a fresh managed account, confirm demo workspace isolation and logout, and watch a second tab receive changes.
4. With a controlled mailbox, request a code, reset the managed password and verify old sessions are rejected. Existing local accounts retain their password login. Enabling managed auth alone does not migrate those accounts to email recovery.

## Budget and data handling

The target budget was **₹0**. No billing activation, paid plans or extra hosting instances were requested. Vercel reported Hobby and Neon reported Free. The [blueprint](render.yaml) sets Render Free and the selected model has a [free tier](https://ai.google.dev/gemini-api/docs/pricing). Provider invoices and actual account-wide spend are **NOT TESTED**. Use synthetic inputs, respect cooldowns and switch to a saved example on a quota error. The verification used dedicated QA identities. No pre-existing user records were deleted.
