# BriefReady AI demo verification

31 December 2026 · Windows · Chrome · Local production build and FastAPI connected to the configured Neon production branch (`br-floral-sun-br1nmqiv`) and direct Google Gemini API (`gemini-3.5-flash-lite`)

**PASS** for local full-stack verification, **live direct free-tier Gemini inference (3/3 documents)**, responsive UI audit (`1360`, `768`, `375`, `320px`), ESLint, Neon DB/Auth/Functions/Realtime, security audit, and 64 automated tests.
**NOT TESTED** for real mailbox receipt of Neon Auth Email OTP password reset codes and public Vercel/Render deployments (pending approval).

## 1. Public & local URLs

- **Local frontend**: `http://localhost:5173` (`http://localhost:5173/login`)
- **Local backend**: `http://localhost:8000/api/v1/health` (`{"status":"ok","max_request_length":15000,"ai_provider":"gemini","ai_configured":true,"ai_model":"gemini-3.5-flash-lite"}`)
- **Public Vercel / Render URLs**: *Pending deployment approval*

## 2. Demo login instructions

Open `/login`, view the **Demo Account** panel (loaded at runtime from `GET /api/v1/auth/demo`; password intentionally excluded from Git), and click **Login with Demo Account**. Each sign-in provisions an isolated temporary workspace expiring on logout or after 2 hours and accepts only the two curated samples (`Juniper Bakery website` and `Fieldwork conference registration`), clearly labeled **Curated sample (no AI)**.

## 3. Three sample requirement documents — expected vs actual live Gemini results

| Document | Expected behavior | Latency | Readiness | Confirmed | Unclear | Missing | Critical missing | Brief objective | Budget | Timeline | DB saved | Cache reused |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `complete` *(Alder Studio website)* | Most categories confirmed, high readiness, zero missing | `6.28s` | `76.2` | `4` | `7` | `0` | `[]` | `Build a marketing website for Alder Studio` | `Approved budget is $4,000 USD` | `To be confirmed` *(2 dates flagged)* | `true` | — |
| `incomplete` *(Retail inventory dashboard)* | Missing budget, deadline, acceptance criteria | `6.67s` | `55.0` | `3` | `1` | `3` | `Delivery date`, `Project budget`, `Acceptance criteria` | `Build a simple inventory dashboard for our two retail shops` | `To be confirmed` | `To be confirmed` | `true` | — |
| `ambiguous` *(Bakery website w/ conflicts)* | Exclusions, vague terms, and conflicting budgets/dates downgraded | `10.31s` | `45.0` | `0` | `11` | `1` | `Responsibilities and dependencies` | `To be confirmed` | `To be confirmed` | `To be confirmed` | `true` | `true` |

Root cause fixed: `provider_schema()` previously left `maxItems: 60` (and `minItems`, `minimum`, `maximum`, `title`), causing HTTP `400 INVALID_ARGUMENT` ("too many states for serving") on `gemini-3.5-flash-lite` (`google-genai 2.34.0`). Stripping those keywords while keeping strict local Pydantic validation resolved it permanently.

## 4. Automated verification suite (64 passing)

| Status | Command | Result |
| --- | --- | --- |
| PASS | Backend `python -m ruff check app tests setup_demo.py smoke.py verify_gemini_live.py` | `All checks passed!` |
| PASS | Backend `python -m pytest -q` | `51 passed, 1 warning in 3.24s` |
| PASS | Backend `python -m alembic check` | `No new upgrade operations detected.` |
| PASS | Backend `python smoke.py` (live Neon, no AI call) | `Database and account checks passed. Neon host. Temporary account removed.` |
| PASS | Backend `python verify_gemini_live.py` (3 live docs) | `cleanup_verified: true`, 3/3 passed, cache reuse passed |
| PASS | Frontend `npm run check` | `svelte-check found 0 errors and 0 warnings` |
| PASS | Frontend `npm run lint` | `eslint .` exited `0` (0 errors, 0 warnings) |
| PASS | Frontend `npm run test` | `Tests 9 passed (9)` |
| PASS | Frontend `npm run build` | `✓ built in 1.48s` (expected Windows `adapter_missing` notice) |
| PASS | Frontend `npm run e2e` (`CHROME_CHANNEL=chrome`) | `3 passed (11.7s)` |
| PASS | Frontend `npm run e2e:live` (`CHROME_CHANNEL=chrome`) | `1 passed (34.5s)` (live Neon DB, Auth, Functions, Realtime) |

## 5. UI, responsive, database & realtime evidence

- **UI audit (`ui_audit.mjs`)**: Checked `/`, `/login`, `/register`, `/forgot-password`, `/dashboard`, `/analyze`, `/projects`, `/settings` across `1360×850`, `768×1024`, `375×812`, plus `/login` at `320×700`. Results: `overflowIssues: []`, `consoleErrors: []`, `pageErrors: []`, `failedRequests: []`.
- **Measured latencies**: `health-1`: `246 ms`, `health-2`: `650 ms`, `auth/demo`: `255 ms`, `/`: `727 ms`, `/login`: `820 ms`, `/register`: `546 ms`, `/forgot-password`: `560 ms`, `/dashboard` (demo Neon Auth login): `2,889 ms`.
- **Database & cleanup**: Failed-run temp account `f86a0a2e-d86f-46ec-911c-1a0c6a6afc08` (`live-ai-cc07862bdff69c01@example.com`) verified and deleted from both `neon_auth.user` and `users` (`0` remaining). `verify_gemini_live.py` enforces verified `try/finally` cleanup.
- **Realtime**: `e2e:live` confirmed `Live updates connected` and live create/rename/delete sync across two Chrome tabs via `projectfeed`.

## 6. Feature verification table (Local vs Production)

| Feature | Local status | Production status |
| --- | --- | --- |
| Landing, login, registration, demo login | PASS | NOT TESTED (pending deploy) |
| Project CRUD, live Gemini analysis, scoring, editing | PASS | NOT TESTED (pending deploy) |
| Clarification questions, checklist, evidence, brief, history | PASS | NOT TESTED (pending deploy) |
| Realtime synchronization & mobile responsiveness | PASS | NOT TESTED (pending deploy) |
| Profile management, password change, logout/invalidation | PASS | NOT TESTED (pending deploy) |
| Password recovery Email OTP (API/UI) | PASS | NOT TESTED (pending deploy) |
| Password recovery real inbox receipt, expiry & reuse | NOT TESTED | NOT TESTED |

## 7. Screenshots & supporting evidence

Stored in `docs/screenshots/` (sanitized; demo password redacted on `login.png`):
`landing.png`, `login.png`, `dashboard.png`, `analyze.png`, `analysis-preview.png`, `requirements-and-score.png`, `questions.png`, `brief.png`, `history.png`, `mobile.png`.

## 8. Three-minute demo script & backup plan

- **0:00–0:25**: Open `/` and toggle the interactive example (problem + target users).
- **0:25–0:55**: Open `/login` → **Login with Demo Account** → `/dashboard` (isolated 2-hour workspace + `Live updates connected`).
- **0:55–1:45**: Show live `gemini-3.5-flash-lite` analysis on a personal account (or `Fieldwork conference registration` curated sample in demo mode), highlighting score, `UNCLEAR` conflicts, `MISSING` items, and instant cache reuse.
- **1:45–2:30**: Save project → highlight evidence → edit requirement → answer question → check deliverable → edit brief → **Reanalyze** → inspect **History → Version 1**.
- **2:30–3:00**: Show second-tab Neon Realtime sync → **Settings** quota view → **Sign out** (revokes cookies and deletes demo data).
- **Backup procedure (if Gemini quota exhausted)**: Use **Demo Account** (`Curated sample (no AI)`) and/or open a previously saved live analysis project in a personal account to show genuine stored Gemini outputs without issuing new API requests.
