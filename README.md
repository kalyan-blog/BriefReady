# BriefReady AI

**Clarify Before You Create.**

Turn unstructured client requests into evidence-linked, scored, editable project briefs before development begins.

- **Live application**: Pending public deployment approval (local preview: `http://localhost:5173`)
- **GitHub repository**: https://github.com/kalyan-blog/BriefReady.git
- **Backend API health (local)**: `http://localhost:8000/api/v1/health`
- **Status**: Local full-stack verified (`64` automated tests passing, live Gemini `gemini-3.5-flash-lite` verified, `₹0` free-tier configuration ready) · GitHub push and public deployment pending approval
- **CI workflow**: Configured in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (runs on `push` and `pull_request`; no remote badge asserted until the latest commit is pushed)

---

## 2. Project Overview

BriefReady AI is a full-stack web application that accepts raw client emails, chat messages, or written requirement descriptions and transforms them into structured, auditable project briefs.

### Purpose
Help individuals and teams validate requirement clarity before committing time, cost estimates, or engineering effort.

### Target Users
- Freelance developers, designers, and consultants scoping client work
- Small software agencies and product studios preparing statements of work
- Student engineering teams and hackathon squads translating prompts into specifications

### Real-World Use Cases
- Auditing a client email for missing deadlines, unapproved budgets, or conflicting scope items
- Sharing prioritized clarification questions with a stakeholder prior to kickoff
- Maintaining a versioned record of how project decisions evolved after manual review and reanalysis

---

## 3. Problem Statement

Projects routinely begin with informal, incomplete, or contradictory requests such as *"build a website with a menu, maybe payments later, modern and fast, ready soon"*. These messages create three concrete risks:

1. **Incomplete information**: Budgets, delivery dates, client responsibilities, and acceptance criteria are frequently omitted, leading to hidden assumptions.
2. **Ambiguous and conflicting statements**: Subjective wishes (*"fast"*, *"modern"*), explicit exclusions (*"no mobile app"*), and contradictory figures (*"\$1,500 or \$1,100"*) cause communication gaps between clients and developers.
3. **Delivery and cost impact**: Unresolved requirements trigger rework, missed deadlines, scope creep, and disputes over what was originally agreed.

---

## 4. Proposed Solution

BriefReady AI applies a **two-stage AI + deterministic verification** pipeline rather than trusting raw LLM summaries:

- **AI-powered requirement analysis**: Google Gemini (`gemini-3.5-flash-lite`) extracts atomic project decisions across six categories (`Scope`, `Features`, `Deadline`, `Budget`, `Responsibilities`, `Acceptance criteria`) and runs an independent second verification pass over each extracted claim.
- **Deterministic evidence extraction**: Python recovers exact verbatim character spans (`source_quote` and `evidence_start`) from the original request, discards ungrounded claims, and checks for negations, vague qualifiers, partial numbers, and conflicting dates or budgets.
- **Requirement readiness scoring**: Computes a transparent weighted completeness score across applicable categories (`Scope 25`, `Features 25`, `Deadline 15`, `Budget 10`, `Responsibilities 10`, `Acceptance criteria 15`; `CONFIRMED = 1`, `UNCLEAR = 0.5`, `MISSING = 0`).
- **Missing and ambiguous detection**: Flags absent applicable categories as `MISSING` without inventing evidence and downgrades vague, excluded, or conflicting items to `UNCLEAR`.
- **Clarification questions**: Generates priority-ordered questions for every `UNCLEAR` and `MISSING` item.
- **Structured project brief generation**: Produces a ten-section editable brief where unresolved items remain explicitly marked `"To be confirmed"`.

---

## 5. Team Details

- **Official hackathon team name**: Revengers
- **Team leader**: Kalyanakumar M
- **Team members**: Kamalaksha S, Kabilan M, Kamalesh S
- **Institution name**: SNS College of Engineering

---

## 6. Key Features

| Feature | Verification status | Notes |
| --- | --- | --- |
| User registration & authentication | Verified (local + Neon Auth) | Managed Better Auth exchanged for rotating `HttpOnly` JWT cookies |
| One-click Demo login | Verified (local + live Neon) | Isolated 2-hour temporary visitor workspace; curated samples only |
| Project management (CRUD, search, sort, filter) | Verified | Optimistic revision locking (`409` on stale updates), cascading delete |
| Live AI requirement analysis | Verified (live Gemini) | Direct `gemini-3.5-flash-lite` free tier (`complete`, `incomplete`, `ambiguous` tested) |
| Requirement readiness score | Verified | Weighted completeness indicator across applicable categories |
| Requirement editing & status overrides | Verified | Preserves original AI text, AI status, and verbatim quotes; marks `User edited` |
| Clarification questions & deliverables checklist | Verified | Priority-ordered tracking with clipboard copy support |
| Evidence extraction & inline highlighting | Verified | Verbatim substring highlights inside the original client request |
| Editable ten-section project brief | Verified | Custom edits preserved across reanalysis |
| Analysis history & workspace snapshots | Verified | Read-only immutable snapshots per run with model attribution |
| Realtime synchronization | Verified (live Neon) | Signed `projectfeed` Function + Neon Realtime across multiple browser tabs |
| Profile management & password change | Verified | Preferences persisted in PostgreSQL; password change revokes other sessions |
| Password recovery (Email OTP) | API/UI verified · Inbox delivery **NOT TESTED** | Wired to Neon Auth free `shared` SMTP (`auth@mail.myneon.app`); requires manual mailbox check |
| Responsive UI | Verified | Desktop (`1360×850`), tablet (`768×1024`), mobile (`375×812`), and `320×700` login with zero overflow |

---

## 7. Technical Stack

| Technology | Category | Purpose |
| --- | --- | --- |
| SvelteKit `3.7.0`, Svelte `5`, TypeScript `6` | Frontend framework | Routing, reactive UI, SSR/same-origin `/api/v1` proxy |
| Tailwind CSS `4`, Bits UI `2`, Lucide Svelte, Inter font | UI styling & components | Accessible responsive design and icons |
| Zod `4` | Frontend validation | Client-side form validation |
| Vite `8`, `@sveltejs/adapter-vercel` `7` | Build & adapter | Production bundling and Vercel packaging |
| Python `3.13`, FastAPI `0.170.4`, Uvicorn `0.58.0` | Backend API | REST endpoints, middleware, validation, OpenAPI docs |
| Pydantic `2.14.4`, `pydantic-settings` | Schemas & config | Request/response validation and environment loading |
| SQLAlchemy `2.0.59`, Psycopg `3.2.13` | ORM & driver | Pooled PostgreSQL queries (`prepare_threshold=None`) |
| Alembic `1.20.1` | Database migrations | Schema versioning (`8e374f30feee_initial.py`) |
| Neon PostgreSQL (Free) | Database | Persistent storage for users, sessions, projects, runs, briefs |
| Neon Auth (Managed Better Auth) | Authentication & OTP | Account identity, login verification, shared SMTP Email OTP |
| Neon Functions (`project-feed.ts`) | Serverless compute | Verifies HMAC-signed feed requests and seals Realtime queries |
| Neon Realtime (`@neon/realtime` `0.3.1`) | Live sync | Pushes live project list updates across open browser tabs |
| Google Gemini API (`google-genai` `2.34.0`) | AI inference | Direct structured extraction and claim verification |
| `gemini-3.5-flash-lite` | Active AI model | Free-tier structured-output model (default `minimal` thinking) |
| PyJWT `2.15.1`, `argon2-cffi` `25.1.0` | Security | Rotating JWT session cookies and local Argon2id hashing |
| HTTPX `0.29.0` | HTTP client | Calls Neon Auth and `projectfeed` Function |
| Vercel Hobby (target) | Frontend hosting | Planned free-tier deployment (pending approval) |
| Render Free (target) | Backend hosting | Planned free-tier deployment via `render.yaml` (pending approval) |
| Git & GitHub | Version control | Source hosting (`https://github.com/kalyan-blog/BriefReady.git`) |
| GitHub Actions | CI/CD | Automated Ruff, Pytest, Alembic, svelte-check, ESLint, Vitest, build, E2E |
| Pytest, Vitest `4`, Playwright `1.56` | Testing | Backend integration, frontend component, and browser E2E suites |
| ESLint `10.17.0` (`eslint-plugin-svelte`), Ruff, Prettier | Code quality | Frontend/backend linting and formatting |

---

## 8. System Architecture

```mermaid
flowchart LR
  User["User (Browser)"]
  FE["SvelteKit Frontend (Vercel Hobby)"]
  Proxy["Same-Origin Proxy (/api/v1/[...path])"]
  API["FastAPI Backend (Render Free)"]
  Gemini["Google Gemini API (gemini-3.5-flash-lite)"]
  PG["Neon PostgreSQL (Free)"]
  Auth["Neon Auth (Managed Better Auth)"]
  Fn["Neon Function (projectfeed)"]
  RT["Neon Realtime (WebSocket)"]

  User --> FE
  FE --> Proxy
  Proxy --> API
  API -->|"Structured extract + verify"| Gemini
  API -->|"SQLAlchemy + Psycopg 3"| PG
  API -->|"Identity + Email OTP"| Auth
  API -->|"HMAC-signed request"| Fn
  Fn -->|"Sealed query token"| API
  FE -->|"Subscribed live feed"| RT
  RT --> PG
```

### How components communicate
1. The browser calls same-origin `/api/v1/*` routes on SvelteKit. In production, the SvelteKit server proxy forwards requests, `Origin`, `X-BriefReady`, `Content-Type`, and `br_access`/`br_refresh` cookies to `API_ORIGIN` (keeping cookies first-party and eliminating hardcoded `localhost` URLs).
2. FastAPI validates CSRF headers, origin, and session cookies against `login_sessions` in Neon PostgreSQL.
3. For authentication and Email OTP password reset, FastAPI calls Neon Auth server-side, verifies the returned identity, closes the temporary provider session, and issues BriefReady's own rotating `HttpOnly` cookies.
4. For analysis, FastAPI checks the per-user cache/saved runs, enforces daily quotas and cooldowns under a row lock, invokes direct Google Gemini twice (extract + verify), runs deterministic Python evidence/conflict checks, computes the readiness score, and builds the draft brief.
5. For live updates, FastAPI signs a short-lived HMAC request to the `projectfeed` Neon Function, which returns a sealed owner/session-scoped Neon Realtime query so other tabs refresh automatically when projects change.

---

## 9. Application Workflow

Verified against the backend routes and SvelteKit pages:

1. User registers (`/register`) or logs in (`/login`, personal or one-click demo).
2. User opens **New analysis** (`/analyze`) and submits a raw client request (`20`–`15,000` characters) or selects a curated demo sample.
3. Backend validates input length, checks per-user cache/DB reuse (personal accounts only), and reserves quota under a PostgreSQL user row lock.
4. For live requests, FastAPI calls `gemini-3.5-flash-lite` to extract atomic claims and independently audit each non-missing claim against its quote and the full source.
5. Python evidence validation (`validation_service.py`) recovers exact character spans, flags exclusions/conflicts/vague phrasing as `UNCLEAR`, discards ungrounded claims, and marks absent applicable categories `MISSING`.
6. Readiness scoring (`readiness_service.py`) computes the weighted percentage and critical missing list.
7. Clarification questions and the ten-section draft brief (`brief_service.py`) are built and returned as an unsaved preview with a one-hour approval digest.
8. User reviews the preview and clicks **Save project** (`POST /api/v1/projects`), persisting the project, run #1, requirements, questions, and brief atomically in Neon PostgreSQL.
9. User edits requirements, overrides statuses, checks deliverables, answers clarification questions, and customizes the brief (optimistic `revision` checks prevent silent overwrites).
10. User can run **Reanalyze** to create a new version while preserving manual edits, answered questions, checklist states, custom brief sections, and previous snapshots in **History**.

---

## 10. Project Folder Structure

```text
BriefReady AI/
├── .github/workflows/ci.yml      # GitHub Actions CI pipeline
├── .env.example                  # Root environment placeholder guide
├── neon.ts                       # Neon Auth, Realtime, Functions (+ optional AI Gateway) config
├── project-feed.ts               # Neon Function sealing owner/session Realtime queries
├── render.yaml                   # Render Free web service Blueprint
├── package.json                  # Root helper scripts (build, dev, lint, start)
├── README.md                     # Complete project documentation
├── DEMO_VERIFICATION.md          # Detailed verification results & evidence
├── PRODUCTION_READINESS.md       # Readiness verdict, demo script & viva Q&A
├── docs/screenshots/             # Sanitized application screenshots
├── scripts/restart-api.ps1       # Local Windows FastAPI restart/stop helper
├── backend/
│   ├── alembic/                  # Alembic env & initial migration (8e374f30feee)
│   ├── alembic.ini               # Alembic configuration
│   ├── app/
│   │   ├── api/routes/           # health, auth, analysis, projects, requirements, brief, feed
│   │   ├── core/                 # config, security (JWT/Argon2id), dependencies (ownership)
│   │   ├── database/             # SQLAlchemy Base & pooled session engine
│   │   ├── models/               # ORM models (8 tables)
│   │   ├── schemas/              # Pydantic request/response & AI schemas
│   │   ├── services/             # gemini, extraction, validation, readiness, brief, demo, neon_auth, samples
│   │   ├── utils/                # Normalization & character-offset evidence matching
│   │   └── main.py               # FastAPI app, CSRF/CORS middleware & exception handlers
│   ├── tests/                    # Pytest integration/unit suite & Playwright fixture server
│   ├── verify_gemini_live.py     # Opt-in 3-document live Gemini verification with auto cleanup
│   ├── smoke.py                  # Opt-in Neon DB/Auth (+ optional --live AI) smoke test
│   ├── setup_demo.py             # Provision, verify, or prune demo principal
│   ├── pyproject.toml            # Pytest & Ruff config
│   ├── requirements*.txt/.in     # Runtime & dev Python dependencies
│   └── .env.example              # Backend environment template
└── frontend/
    ├── config/svelte.config.js   # Vercel adapter config (skipped on plain Windows local builds)
    ├── e2e/                      # Playwright isolated (workspace, demo) & live E2E specs
    ├── src/
    │   ├── lib/api/              # Typed API clients & fetch wrapper
    │   ├── lib/components/       # Reusable UI (analysis, brief, common, dashboard, layout, requirements)
    │   ├── lib/stores/           # Svelte 5 account store
    │   ├── lib/types/            # TypeScript domain types
    │   ├── lib/utils/            # Formatting & example text
    │   └── routes/               # Landing, login, register, forgot-password, workspace & /api/v1 proxy
    ├── static/mark.svg           # Brand icon
    ├── eslint.config.js          # ESLint flat config (Svelte 5 + TypeScript)
    ├── playwright*.config.ts     # Isolated & live Playwright configurations
    ├── tsconfig.json             # Strict TypeScript configuration
    ├── vite.config.ts            # Vite + SvelteKit + Tailwind + Vitest config
    ├── vercel.json               # Vercel build & security headers
    └── .env.example              # Frontend environment template
```

*(Excluded: `node_modules/`, `.venv/`, `.local/`, `.neon`, `.env`, `.env.local`, `.svelte-kit/`, `.vercel/`, caches, logs, and `test-results/`.)*

---

## 11. Prerequisites

- **Git**
- **Node.js `24`** and **npm** (CI uses Node `24`; verified locally on `v24.18.0` / npm `11.16.0`)
- **Python `3.12` or `3.13`** (Render & CI pin `3.13` / `3.13.14`; verified locally on `3.13.14`)
- **Neon account** (Free plan — for PostgreSQL, Auth, Functions, and Realtime) or local PostgreSQL `17`
- **Google Gemini API key** (Free tier from Google AI Studio; no billing account or credit card required)

---

## 12. Local Installation and Setup

```bash
git clone https://github.com/kalyan-blog/BriefReady.git
cd BriefReady
```

### Windows PowerShell
Install root Neon config packages (optional if only running locally without deploying Neon Functions):
```powershell
npm.cmd ci
```

### macOS / Linux
```bash
npm ci
```

---

## 13. Backend Setup and Running Commands

### Windows PowerShell
```powershell
Set-Location backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }

# Generate SECRET_KEY (>=32 chars):
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"

# Edit backend/.env with DATABASE_URL, SECRET_KEY, GEMINI_API_KEY, GEMINI_MODEL=gemini-3.5-flash-lite
# (and optional Neon Auth/Realtime/Demo variables).

# Run migrations:
.\.venv\Scripts\python.exe -m alembic upgrade head

# Start FastAPI:
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
*(In this configured workspace, run `.\scripts\restart-api.ps1` from the repository root to restart FastAPI cleanly on port `8000`.)*

### macOS / Linux
```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
test -f .env || cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
# Edit backend/.env before continuing
python -m alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000
```

- **Swagger API documentation**: `http://localhost:8000/docs`
- **Backend health endpoint**: `http://localhost:8000/api/v1/health`

---

## 14. Frontend Setup and Running Commands

### Windows PowerShell
```powershell
Set-Location frontend
npm.cmd ci
if (!(Test-Path .env)) { Copy-Item .env.example .env }

# Development server:
npm.cmd run dev -- --strictPort

# Production build & preview:
npm.cmd run build
npm.cmd run preview -- --port 5173 --strictPort
```

### macOS / Linux
```bash
cd frontend
npm ci
test -f .env || cp .env.example .env
npm run dev -- --strictPort
# Production build & preview:
npm run build
npm run preview -- --port 5173 --strictPort
```

- **Local frontend URL**: `http://localhost:5173` *(use `localhost` consistently so session cookies match `FRONTEND_URL`)*

---

## 15. Environment Variables

### Backend (`backend/.env` or Render environment)

| Variable | Required | Purpose | Safe Example / Placeholder |
| --- | --- | --- | --- |
| `DATABASE_URL` | Yes | Runtime PostgreSQL URL (Neon pooled recommended) | `postgresql+psycopg://USER:PASSWORD@HOST/DBNAME?sslmode=require` |
| `DATABASE_URL_UNPOOLED` | Optional | Direct PostgreSQL URL used by Alembic migrations | `postgresql+psycopg://USER:PASSWORD@HOST/DBNAME?sslmode=require` |
| `SECRET_KEY` | Yes | JWT signing key (≥32 random chars) | `replace-with-at-least-32-random-characters` |
| `ENVIRONMENT` | Yes | `development`, `test`, or `production` | `development` |
| `FRONTEND_URL` | Yes | Primary exact allowed browser origin | `http://localhost:5173` |
| `ALLOWED_ORIGINS` | Optional | Comma-separated extra exact allowed origins (HTTPS in prod) | `https://preview.example.app` |
| `AI_PROVIDER` | Optional | Active provider (`gemini` default; `neon_ai_gateway` optional) | `gemini` |
| `GEMINI_API_KEY` | Yes (for AI) | Free-tier Google AI Studio API key (backend-only) | `your-google-ai-studio-api-key` |
| `GEMINI_MODEL` | Optional | Model ID (defaults to `gemini-3.5-flash-lite` for direct Gemini) | `gemini-3.5-flash-lite` |
| `GEMINI_MAX_OUTPUT_TOKENS` | Optional | Upper bound on output tokens (`4096` extract / `2048` verify) | `4096` |
| `GEMINI_THINKING_LEVEL` | Optional | Override (`minimal`, `low`, `medium`, `high`) | *(empty = model default)* |
| `GEMINI_TIMEOUT_SECONDS` | Optional | Per-call timeout in seconds (`1`–`90`) | `30` |
| `MAX_REQUEST_LENGTH` | Optional | Max Unicode chars per client request (`20`–`50000`) | `15000` |
| `DAILY_QUOTA` | Optional | Daily AI analyses per personal user (UTC) | `20` |
| `DEMO_DAILY_QUOTA` | Optional | Daily sample previews per demo visitor (UTC) | `20` |
| `COOLDOWN_SECONDS` | Optional | Cooldown between personal AI calls | `10` |
| `DEMO_COOLDOWN_SECONDS` | Optional | Cooldown between demo previews (`2` on Render) | `0` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Optional | Access JWT lifetime (`1`–`60`) | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Optional | Refresh JWT lifetime (`1`–`30`) | `7` |
| `NEON_AUTH_BASE_URL` | Optional | Enables Managed Better Auth + Email OTP recovery | `https://YOUR-BRANCH.neonauth.REGION.aws.neon.tech/neondb/auth` |
| `NEON_REALTIME_URL` | Optional | Neon Realtime WebSocket endpoint | `https://YOUR-BRANCH.rt.REGION.aws.neon.tech/` |
| `NEON_REALTIME_SECRET` | Optional | Shared HMAC secret for `projectfeed` Function | `replace-with-shared-secret` |
| `NEON_BRANCH_ID` | Optional | Neon branch ID used to construct Function URL | `br-example` |
| `NEON_FUNCTION_HOST_SUFFIX` | Optional | Neon Function host suffix | `.compute.REGION.aws.neon.tech` |
| `NEON_AI_GATEWAY_BASE_URL` | Optional | Only used when `AI_PROVIDER=neon_ai_gateway` | *(empty)* |
| `NEON_AI_GATEWAY_TOKEN` | Optional | Only used when `AI_PROVIDER=neon_ai_gateway` | *(empty)* |
| `DEMO_EMAIL` | Optional | Reserved demo account email | `demo@briefready.ai` |
| `DEMO_PUBLIC_PASSWORD` | Optional | Public password displayed on `/login` (10–128 chars) | `replace-with-public-demo-password` |
| `DEMO_NEON_PASSWORD` | Optional | Separate private Neon Auth password (24–128 chars) | `replace-with-private-demo-password` |

### Frontend (`frontend/.env` or Vercel environment)

| Variable | Required | Purpose | Safe Example / Placeholder |
| --- | --- | --- | --- |
| `PUBLIC_API_BASE_URL` | Yes | Browser API base URL (build-time) | Local: `http://localhost:8000/api/v1` · Prod: `/api/v1` |
| `API_ORIGIN` | Prod / proxy | Server-only Render backend origin forwarded by `/api/v1/[...path]` | `https://your-backend.onrender.com` |

---

## 16. Database Configuration

- **Engine**: Neon PostgreSQL (Free plan). FastAPI uses bounded pooled Psycopg 3 connections (`pool_size=5`, `max_overflow=5`, `prepare_threshold=None`, `pool_pre_ping=True`, `sslmode=require` in production).
- **Migrations**: Managed by Alembic (`backend/alembic/versions/8e374f30feee_initial.py`); uses `DATABASE_URL_UNPOOLED` when set.
  ```bash
  python -m alembic upgrade head
  python -m alembic check
  ```
- **Tables (8)**:
  - `users` — accounts, preferences (`show_evidence`), and marker hashes (`!neon` or `!demo-visitor`)
  - `login_sessions` — active/revoked refresh session records
  - `analysis_usage` — UTC quota tracking, failure counts, cached preview rows, single-use approval digests
  - `projects` — project title, immutable original request, revision counter, excluded items
  - `analysis_runs` — versioned raw validated AI results, model identifier, and prior workspace snapshots
  - `requirements` — AI text/status, optional user override, effective status, verbatim quote, offset, checked state
  - `clarification_questions` — priority-ordered open/answered questions linked to requirements
  - `project_briefs` — ten-section editable JSON brief, edited fields, deliverables, unresolved items, readiness score
- **Neon Auth, Functions & Realtime**: Provisioned declaratively in [`neon.ts`](neon.ts) and [`project-feed.ts`](project-feed.ts). FastAPI signs a short-lived HMAC token to fetch a sealed Realtime query from `projectfeed`, ensuring each browser only observes its own owner/session project changes.

---

## 17. AI Integration

- **Provider**: Direct Google Gemini Developer API via official `google-genai==2.34.0` SDK (`AI_PROVIDER=gemini`).
- **Active model**: `gemini-3.5-flash-lite` (free-tier eligible, structured output support, defaults to `minimal` thinking level for low latency and low token usage).
- **Why direct Gemini instead of Neon AI Gateway?** The Neon organization returned HTTP `403` billing restrictions on Neon AI Gateway. Switching the default to direct Google Gemini API keeps inference strictly at **₹0** with zero billing requirements. The Neon AI Gateway adapter remains in the codebase purely as an optional opt-in (`AI_PROVIDER=neon_ai_gateway`) and is never called automatically.
- **Schema compatibility fix**: `provider_schema()` strips `pattern`, `minLength`, `maxLength`, `minItems`, `maxItems`, `minimum`, `maximum`, and `title` before sending JSON schemas to Gemini, avoiding Gemini's HTTP `400 INVALID_ARGUMENT` state-explosion error caused by `maxItems: 60` while keeping strict local Pydantic validation intact.
- **Free-tier optimizations & error handling**:
  - Compact prompts and compact JSON serialization (`separators=(",", ":")`)
  - Output token caps (`4096` extraction, `2048` verification) and SDK `attempts=1` (no retry quota burn)
  - Per-user bounded 1-hour TTL cache + same-user `AnalysisRun` reuse (bypassed on explicit `Reanalyze`, isolated per user)
  - Explicit failure codes without mock fallbacks: `429` (quota/rate limit), `503` (missing/rejected key or model), `504` (timeout), `502` (provider outage/invalid JSON)
  - Demo samples (`Curated sample (no AI)`) never call Gemini

---

## 18. Render Backend Deployment (Free Plan)

[`render.yaml`](render.yaml) is preconfigured for Render's Free Web Service (`plan: free`, no credit card required):

1. Push the approved commit to GitHub.
2. Sign in to Render and connect `https://github.com/kalyan-blog/BriefReady.git`.
3. Create a **Blueprint** from `render.yaml` (or create a Web Service manually with Root Directory `backend` and Runtime `Python 3`).
4. Verify Instance Type is **Free** (`plan: free`).
5. Verify Build Command: `python -m pip install -r requirements.txt`.
6. Verify Start Command (runs idempotent migrations on startup because `preDeployCommand` is paid-only on Render):
   `python -m alembic upgrade head && python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --no-access-log`
7. Set Health Check Path to `/api/v1/health`.
8. Configure environment variables securely in the Render Dashboard: `DATABASE_URL`, `DATABASE_URL_UNPOOLED`, `GEMINI_API_KEY`, `FRONTEND_URL` (your Vercel HTTPS origin), and optional Neon Auth/Realtime/Demo variables (`ENVIRONMENT=production`, `AI_PROVIDER=gemini`, `GEMINI_MODEL=gemini-3.5-flash-lite`, and generated `SECRET_KEY` are set in `render.yaml`).
9. Deploy and inspect logs to confirm `alembic upgrade head` and Uvicorn startup succeed.
10. Test `https://<your-render-service>.onrender.com/api/v1/health`.
11. Note cold starts: Render Free spins down after ~15 minutes idle and takes roughly 15–50 seconds to wake on the next request.

- **Deployed Render URL**: *Pending deployment approval*

---

## 19. Vercel Frontend Deployment (Hobby Plan)

1. Import `https://github.com/kalyan-blog/BriefReady.git` in Vercel (Hobby plan, personal/non-commercial use, no credit card required).
2. Set **Root Directory** to `frontend`.
3. Framework preset: **SvelteKit** (Node.js `24`; [`frontend/config/svelte.config.js`](frontend/config/svelte.config.js) enables `@sveltejs/adapter-vercel` automatically on Linux/Vercel).
4. Build Command: `npm run build` (per [`frontend/vercel.json`](frontend/vercel.json)).
5. Set environment variables:
   - `PUBLIC_API_BASE_URL=/api/v1`
   - `API_ORIGIN=https://<your-render-service>.onrender.com`
6. Deploy and note the assigned `https://*.vercel.app` URL.
7. Update Render `FRONTEND_URL` to match that exact Vercel HTTPS origin (and restart/redeploy Render if needed).
8. Register the Vercel HTTPS origin in Neon Auth:
   ```bash
   neon neon-auth domain add https://<your-app>.vercel.app
   ```
9. Open the deployed site in an incognito browser to verify login, cookie persistence, `/api/v1/health` proxying, live Gemini analysis, and Neon Realtime.

- **Deployed Vercel URL**: *Pending deployment approval*

---

## 20. API Documentation

All routes are mounted under `/api/v1` (`27` method/path combinations):

| Method | Endpoint | Purpose | Auth |
| --- | --- | --- | --- |
| `GET` | `/api/v1/health` | DB check, max request length, AI provider/model status | Public |
| `GET` | `/api/v1/auth/demo` | Returns public demo email & password if configured | Public |
| `POST` | `/api/v1/auth/register` | Register a personal account and issue session cookies | Public |
| `POST` | `/api/v1/auth/login` | Sign in (personal or disposable demo visitor) | Public |
| `POST` | `/api/v1/auth/refresh` | Rotate access and refresh JWT cookies | Refresh cookie |
| `POST` | `/api/v1/auth/logout` | Revoke session (deletes demo visitor workspace) | Optional cookie |
| `GET` | `/api/v1/auth/me` | Current user profile | Session |
| `PUT` | `/api/v1/auth/me` | Update name and `show_evidence` preference (personal only) | Session |
| `POST` | `/api/v1/auth/password` | Change password and revoke other sessions (personal only) | Session |
| `POST` | `/api/v1/auth/forgot-password` | Request Neon Auth Email OTP reset (`501` if unconfigured) | Public |
| `POST` | `/api/v1/auth/reset-password` | Verify OTP, reset password, revoke all sessions | Public |
| `POST` | `/api/v1/analyze` | Analyze request (live Gemini or curated demo sample) | Session |
| `GET` | `/api/v1/samples` | List curated demo sample requests (empty for personal users) | Session |
| `GET` | `/api/v1/usage` | Daily UTC attempts, failures, cached count, and quota limit | Session |
| `GET` | `/api/v1/project-feed` | Sealed Neon Realtime subscription for live project sync | Session |
| `GET` | `/api/v1/projects` | List owned projects ordered by `updated_at` | Session |
| `POST` | `/api/v1/projects` | Approve and save a verified preview (single-use digest) | Session |
| `GET` | `/api/v1/projects/{project_id}` | Read project, requirements, questions, brief, history | Owner |
| `PUT` | `/api/v1/projects/{project_id}` | Rename project (requires matching `revision`) | Owner |
| `DELETE` | `/api/v1/projects/{project_id}` | Delete project and cascade child records | Owner |
| `POST` | `/api/v1/projects/{project_id}/reanalyze` | Re-run analysis on immutable request, keep edits/snapshots | Owner |
| `GET` | `/api/v1/projects/{project_id}/runs/{number}` | Fetch historical analysis run and workspace snapshot | Owner |
| `PUT` | `/api/v1/projects/{project_id}/questions/{question_id}` | Mark clarification question answered/open | Owner |
| `GET` | `/api/v1/projects/{project_id}/brief` | Read current project brief | Owner |
| `PUT` | `/api/v1/projects/{project_id}/brief` | Save edited project brief sections | Owner |
| `PUT` | `/api/v1/requirements/{requirement_id}` | Edit text, override status, or toggle checklist item | Owner |
| `DELETE` | `/api/v1/requirements/{requirement_id}` | Remove requirement and exclude from future reanalyses | Owner |

- **Local Swagger UI**: `http://localhost:8000/docs`
- **Production Swagger UI**: *Available at `https://<your-render-service>.onrender.com/docs` after deployment*

---

## 21. Application Screenshots

Captured from the running local production preview (`http://localhost:5173`). Workspace screenshots use the **Fieldwork conference registration** curated sample (zero personal data); the displayed demo password on `/login` is redacted.

![Landing page](docs/screenshots/landing.png)
*Landing page with interactive example toggle.*

![Login page with redacted demo password](docs/screenshots/login.png)
*Sign-in screen and one-click Demo Account panel (demo password redacted).*

![Dashboard](docs/screenshots/dashboard.png)
*Workspace dashboard displaying project count, average readiness, and recent activity.*

![New analysis](docs/screenshots/analyze.png)
*New analysis screen showing sample selector and character limits.*

![Analysis preview and readiness score](docs/screenshots/analysis-preview.png)
*Analysis preview with `85%` readiness gauge, critical gap banner, and `Curated sample (no AI)` label.*

![Requirements and evidence highlighting](docs/screenshots/requirements-and-score.png)
*Project requirements view highlighting verbatim evidence inside the original request.*

![Clarification questions](docs/screenshots/questions.png)
*Priority-ordered clarification questions tab.*

![Generated project brief](docs/screenshots/brief.png)
*Editable ten-section project brief keeping conflicting budgets as `"To be confirmed"`.*

![Analysis history](docs/screenshots/history.png)
*Analysis history comparing versions and pre-reanalysis snapshots.*

![Mobile interface](docs/screenshots/mobile.png)
*Responsive mobile view (`375×812`) with zero horizontal overflow.*

---

## 22. Demo Access

- **Local URL**: `http://localhost:5173/login` *(Public URL pending deployment approval)*
- **Provisioning**: Set `DEMO_EMAIL`, `DEMO_PUBLIC_PASSWORD`, and `DEMO_NEON_PASSWORD` in backend environment and run `python setup_demo.py` from `backend/`.
- **How to try it**: Open `/login` and click **Login with Demo Account** (credentials load dynamically from `GET /api/v1/auth/demo`; the password value is intentionally omitted from Git).
- **Sample walkthrough**: Choose **New analysis → Fieldwork conference registration → Build sample preview**, click **Save project**, highlight evidence quotes, edit a requirement, answer a question, check a deliverable, edit **Project brief**, run **Reanalyze**, view **History**, and click **Sign out** to discard the temporary workspace.

---

## 23. Testing and Verification

Latest verified results (31 December 2026 — **64 automated tests passing**, zero failures):

- **Backend**: `ruff check` (`All checks passed!`), `pytest -q` (`51 passed, 1 warning in 3.24s`), `alembic check` (`No new upgrade operations detected.`), `smoke.py` (`Database and account checks passed. Neon host. Temporary account removed.`), `verify_gemini_live.py` (`3/3` live documents passed on `gemini-3.5-flash-lite`, `cleanup_verified: true`).
- **Frontend**: `npm run check` (`0 errors, 0 warnings`), `npm run lint` (`0 errors, 0 warnings`), `npm run test` (`9 passed`), `npm run build` (`✓ built in 1.48s`), `npm run e2e` (`3 passed in 11.7s`), `npm run e2e:live` (`1 passed in 34.5s`).
- **Responsive UI & latency audit**: Desktop (`1360×850`), tablet (`768×1024`), mobile (`375×812`), and `320×700` login — `0` overflow, `0` console errors, `0` broken links, `0` failed requests.
- **Security audit**: `0` credential hits across `126` repo files and Git history; `0` leaks across `67` built client assets.

```powershell
# Backend (isolated _test database)
Set-Location backend
$env:TEST_DATABASE_URL = "postgresql+psycopg://USER:PASS@127.0.0.1:55438/briefready_test"
.\.venv\Scripts\python.exe -m ruff check app tests setup_demo.py smoke.py verify_gemini_live.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe smoke.py
.\.venv\Scripts\python.exe verify_gemini_live.py   # consumes free-tier Gemini quota (3 docs)

# Frontend
Set-Location ../frontend
npm.cmd run check
npm.cmd run lint
npm.cmd test
npm.cmd run build
$env:CHROME_CHANNEL = "chrome"
npm.cmd run e2e
npm.cmd run e2e:live   # requires running local API + preview
```

See [DEMO_VERIFICATION.md](DEMO_VERIFICATION.md) and [PRODUCTION_READINESS.md](PRODUCTION_READINESS.md) for full outputs, latency tables, the three-minute demo script, and viva Q&A.

---

## 24. Security Implementation

- **Authentication & sessions**: Neon Auth (Managed Better Auth) or local Argon2id hashes, exchanged for short-lived rotating access/refresh JWTs backed by `login_sessions` rows in PostgreSQL.
- **Cookies**: `HttpOnly`, `SameSite=Lax`, `Path=/api/v1`, `Secure` in production; matching attributes on logout deletion.
- **CSRF & CORS**: Every non-GET/HEAD/OPTIONS request requires `X-BriefReady: 1` and an exact match against `FRONTEND_URL` / `ALLOWED_ORIGINS`.
- **Input validation & safety**: Strict Pydantic bounds (`20`–`15,000` chars, null-byte rejection, `2 MB` body cap), prompt-injection boundary instructions, and independent evidence verification.
- **User & demo isolation**: Every project/requirement query is owner-scoped (`404` on cross-user access); demo workspaces use isolated temporary visitor rows (`!demo-visitor`) deleted on logout or 2-hour expiry.
- **Password recovery security**: Anti-enumerating responses, demo account blocked (`403`), single-use expiring OTPs, full `login_sessions` revocation on reset.
- **Quota & secret protection**: Per-user PostgreSQL-serialized daily quotas and cooldowns; `GEMINI_API_KEY` and all DB/signing secrets remain strictly server-side; `.gitignore` and secret scans protect Git history and client bundles.

---

## 25. Free-Tier Deployment and Cost

| Service | Selected Plan | Verified Cost | Key Free-Tier Limits |
| --- | --- | --- | --- |
| Vercel | Hobby | ₹0 (no card required) | Personal/non-commercial only; 100 GB bandwidth, 1M function/edge requests/mo |
| Render | Free | ₹0 (no card required) | 512 MB RAM, 750 hrs/mo, sleeps after 15 min idle (~50 s cold start) |
| Neon | Free | ₹0 (no card required) | PostgreSQL, Managed Better Auth (`shared` SMTP), Functions, Realtime |
| Google Gemini | Free tier (`gemini-3.5-flash-lite`) | ₹0 (no card required) | Rate-limited RPM/RPD; free-tier prompts may be used to improve Google products |
| GitHub | Free | ₹0 | Public repository hosting and Actions CI minutes |
| **Total** | | **₹0** | |

---

## 26. Known Limitations

- **Render Free cold starts**: First request after ~15 minutes idle takes ~15–50 seconds; the SvelteKit proxy waits up to 65 seconds and returns a friendly retry message if still waking.
- **Gemini free-tier quotas & data terms**: Exceeding RPM/RPD returns HTTP `429`. Users are warned not to submit confidential client data.
- **Shared SMTP Email OTP**: Neon Auth's `auth@mail.myneon.app` sender is free for development/low-volume testing only (rate-limited, Neon-branded).
- **Real inbox OTP receipt**: Marked **NOT TESTED** until manually verified against a user-owned mailbox.
- **Public deployment**: Render Free and Vercel Hobby deployments have not yet been executed (awaiting approval).
- **In-memory cache**: 1-hour preview cache is process-local and resets on restart/spin-down (saved `AnalysisRun` DB lookups persist).

---

## 27. Future Enhancements *(planned — not implemented)*

- File upload ingestion (PDF/DOCX/email threads) and voice-note transcription
- Custom SMTP integration (e.g., Resend) once a custom domain is available
- Team workspaces, comments, and stakeholder approval links
- Export briefs as formatted PDF, Markdown, or Jira/Linear issues
- Persistent Redis/PostgreSQL preview cache shared across multiple instances

---

## 28. License

No `LICENSE` file is currently present in the repository. No license has been assigned pending owner approval.

---

## 29. Acknowledgements

- **Google Gemini API** and `google-genai` SDK for free-tier structured extraction and auditing
- **Neon** for free-tier Lakebase PostgreSQL, Managed Better Auth, Functions, and Realtime
- **SvelteKit**, **FastAPI**, **SQLAlchemy**, **Alembic**, **Tailwind CSS**, **Playwright**, **Vitest**, and **Pytest** open-source ecosystems
- **Render** and **Vercel** for free-tier developer hosting

---

## 30. Project Links

- **GitHub repository**: https://github.com/kalyan-blog/BriefReady.git
- **Local frontend**: `http://localhost:5173`
- **Local backend & docs**: `http://localhost:8000/api/v1/health` · `http://localhost:8000/docs`
- **Live Vercel frontend**: *Not yet deployed (pending approval)*
- **Live Render backend**: *Not yet deployed (pending approval)*
- **Demo video**: *Not yet recorded*
