# BriefReady AI — Free-Tier Production Readiness

Updated: 31 December 2026 · Budget target: **₹0**

## Verdict

- **Local application, live Gemini AI, security & documentation**: **READY** (64/64 automated tests passing, 0 leaks, 0 lint/type errors, 3/3 live Gemini documents verified, 10 sanitized screenshots captured).
- **GitHub push, public deployment & real inbox OTP test**: **PENDING APPROVAL / NOT TESTED** (do not mark production-ready until public URLs are deployed and tested).

## 1. Deployment & CI Status Snapshot

| Item | Status | Details |
| --- | --- | --- |
| Current committed HEAD | `05fc6e5` | Local free-tier, Gemini fix, ESLint, OTP & docs updates are **uncommitted** awaiting approval |
| GitHub remote / branch | Configured | `https://github.com/kalyan-blog/BriefReady.git` (`main`) |
| GitHub Actions CI | Configured, not yet run on latest changes | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs Ruff, Pytest, Alembic check, svelte-check, ESLint, Vitest, build, and E2E |
| Render Free backend | Blueprint ready, **not yet deployed** | [`render.yaml`](render.yaml) (`plan: free`, startup `alembic upgrade head`, health `/api/v1/health`) |
| Vercel Hobby frontend | Config ready, **not yet deployed** | [`frontend/vercel.json`](frontend/vercel.json), `PUBLIC_API_BASE_URL=/api/v1`, `API_ORIGIN=<render-url>` |
| Neon production branch | Verified locally | `br-floral-sun-br1nmqiv` (PostgreSQL, Auth, `projectfeed` Function, Realtime working; no custom trusted domain added yet) |

## 2. Production Environment Configuration Overview

- **Backend (Render Free)**: `ENVIRONMENT=production`, `AI_PROVIDER=gemini`, `GEMINI_MODEL=gemini-3.5-flash-lite`, `GEMINI_API_KEY` (secret), `DATABASE_URL` (pooled SSL), `DATABASE_URL_UNPOOLED`, `SECRET_KEY` (auto-generated), `FRONTEND_URL` (Vercel HTTPS URL), `DAILY_QUOTA=20`, `DEMO_DAILY_QUOTA=20`, `COOLDOWN_SECONDS=10`, `DEMO_COOLDOWN_SECONDS=2`, optional Neon Auth/Realtime/Demo variables.
- **Frontend (Vercel Hobby)**: `PUBLIC_API_BASE_URL=/api/v1`, `API_ORIGIN=https://<render-service>.onrender.com`.
- **No paid services**: Neon AI Gateway is never called unless `AI_PROVIDER=neon_ai_gateway` is explicitly set.

## 3. Verified Monetary Cost: ₹0

| Service | Plan | Credit Card Required? | Verified Cost |
| --- | --- | --- | --- |
| Vercel | Hobby | No | ₹0 (non-commercial use only) |
| Render | Free Web Service | No | ₹0 (512 MB RAM, sleeps after 15 min idle) |
| Neon | Free | No | ₹0 |
| Google Gemini API | Free Tier (`gemini-3.5-flash-lite`) | No | ₹0 |
| GitHub | Free | No | ₹0 |
| **Total** | | | **₹0** |

## 4. Security Audit & Local Performance Measurements

- **Secret scan**: `0` pattern hits across `126` repo files and Git history; `0` leaks across `5` private `.env`/`.env.local` values (including `GEMINI_API_KEY`); `0` leaks across `67` built client files.
- **`.gitignore`**: Verified covering private `.env*`, `.neon`, `.local/`, `.venv/`, `node_modules/`, `.vercel/`, `test-results/`.
- **App hardening**: `HttpOnly`, `SameSite=Lax` (including `delete_cookie`), `Path=/api/v1`, `Secure` in production, `X-BriefReady: 1` CSRF header, exact origin allowlist, owner-scoped queries, demo isolation, and quota locks.
- **Local health & performance**: `GET /api/v1/health` returned `200` (`ai_provider: "gemini"`, `ai_configured: true`, `ai_model: "gemini-3.5-flash-lite"`) in `246 ms` / `650 ms`; `auth/demo` in `255 ms`; landing `/` in `727 ms`; demo login → `/dashboard` in `2,889 ms`.
- **Production health & performance**: *NOT TESTED (pending deployment).*

## 5. Known Limitations & Remaining Blockers

1. **Public deployment pending approval**: Render Free + Vercel Hobby + `neon neon-auth domain add` not yet executed.
2. **Real inbox Email OTP test**: **NOT TESTED** — requires a real mailbox to verify delivery from `auth@mail.myneon.app`, expiry, single-use rejection, and login reset.
3. **Missing repository metadata**: Team details (Section 5 of `README.md`) and `LICENSE` file require owner input before finalizing.
4. **Free-tier operational limits**: Render cold starts (~15–50 s), Gemini RPM/RPD quotas & free-tier data terms, Neon Auth shared SMTP rate limits & branding, Vercel Hobby non-commercial restriction.
5. **Local `ContextVar` note**: `verify_gemini_live.py` prints `token_usage: null` because Starlette `TestClient` executes sync endpoints in a worker thread; server-side `logger.info` token logging works normally.
