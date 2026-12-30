# BriefReady AI

**Clarify Before You Create.**

BriefReady turns a client message into an evidence-linked project brief. A user reviews a preview, approves a project, checks the source, resolves questions and edits the brief. The current release handles text. Message ingestion, transcription and team collaboration are outside this release.

## This Windows workspace

Dependencies and an isolated PostgreSQL 17 cluster are already installed locally. The development database is `briefready` on `127.0.0.1:55438`. Its generated credentials and signing key are in the ignored `backend/.env`. The local cluster, its password and logs under `.local/` stay out of Git. Keep these files private and keep the data directory if you want to retain local projects.

1. Add `GEMINI_API_KEY` and a structured-output capable `GEMINI_MODEL` to `backend/.env`. If the app is already running, use `.\scripts\restart-api.ps1` from the repository root to load changes and open [BriefReady](http://localhost:5173). Without these values the development API accepts accounts and returns HTTP 503 for analysis. No demonstration data is silently substituted.
2. If the computer has restarted, start the local database from the repository root.

```powershell
$pg = '.\.local\node_modules\@embedded-postgres\windows-x64\native\bin\pg_ctl.exe'
& $pg -D .local/pgdata status
if ($LASTEXITCODE -ne 0) {
    & $pg -D .local/pgdata -l .local/server.log -o "-p 55438 -h 127.0.0.1" start
}
```

3. For a fresh start, open one PowerShell terminal at the repository root and start the API.

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

4. In another PowerShell terminal from the root, start the web app if it is not already running.

```powershell
Set-Location frontend
npm.cmd run dev -- --strictPort
```

Open [BriefReady](http://localhost:5173), [Swagger UI](http://localhost:8000/docs) or the [health endpoint](http://localhost:8000/api/v1/health). For local cookies, use `localhost` consistently in browser URLs. To stop the local database after stopping the app, run `& $pg -D .local/pgdata stop -m fast` from the root in the terminal where you set `$pg`.

Use Ctrl+C for foreground servers. For the background API launched in this workspace, use `.\scripts\restart-api.ps1 -StopOnly`. To stop a background Vite instance, confirm the process listening on port 5173 is the workspace's Vite process in Task Manager before ending it.

## Fresh checkout

Use Python 3.12 or 3.13, Node.js 24, npm and PostgreSQL. The tested stack uses Python 3.13, Node 24, PostgreSQL 17, FastAPI, Pydantic v2, Google Gen AI, SQLAlchemy 2, Psycopg 3, Alembic, PyJWT, Argon2id, SvelteKit 3, Svelte 5, TypeScript, Tailwind CSS v4, Lucide Svelte, Bits UI and Zod.

### PowerShell

```powershell
Set-Location backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
Set-Location ../frontend
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd ci
```

Fill the environment files as described below. Use the two terminal commands above for migration and startup.

### Linux and macOS

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
test -f .env || cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
# Fill backend/.env before continuing
python -m alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000
```

In a second terminal from the repository root, run the frontend.

```bash
cd frontend
test -f .env || cp .env.example .env
npm ci
npm run dev -- --strictPort
```

## Environment and database

Use a dedicated Neon branch and an empty PostgreSQL database. Convert the Neon connection string scheme to `postgresql+psycopg://`, keep SSL enabled and URL-encode special characters in credentials. A direct endpoint works with the app's bounded pool. A Neon pooled endpoint also works with automatic server-side statement preparation disabled. Use the direct endpoint for schema migrations when available. Each process has a pool of five connections with up to five overflow connections. Reserve capacity for migrations and other workers.

| Backend variable | Value or default |
| --- | --- |
| DATABASE_URL | `postgresql+psycopg://USER:PASSWORD@HOST/DBNAME?sslmode=require` |
| SECRET_KEY | A private random signing key of at least 32 characters, shared across API workers |
| GEMINI_API_KEY, GEMINI_MODEL | Server-only credentials and an explicit model ID for [structured output](https://ai.google.dev/gemini-api/docs/structured-output) |
| FRONTEND_URL | One exact allowed browser origin, locally `http://localhost:5173` |
| ENVIRONMENT | `development`, `test` or `production`. Production requires SSL, HTTPS and Gemini configuration |
| ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS | 30 minutes and 7 days |
| MAX_REQUEST_LENGTH | 15000 Unicode code points, minimum input 20 after trimming |
| DAILY_QUOTA, COOLDOWN_SECONDS | 30 attempts per UTC day, 10 seconds between attempts per user |
| GEMINI_TIMEOUT_SECONDS | 30 per provider call |

The frontend reads `PUBLIC_API_BASE_URL` at build time. Use `http://localhost:8000/api/v1` for direct local requests. For deployment set it to `/api/v1` and provide the SvelteKit server with a private `API_ORIGIN` such as `https://your-api.onrender.com`. The same-origin gateway forwards the two session cookies and selected headers to that fixed host. Never put provider keys, database URLs or signing secrets into public variables.

## How a request becomes a brief

- `POST /api/v1/analyze` validates untrimmed source text and reserves usage under a PostgreSQL user lock. The network call runs after the lock is released. Shared usage rows count errors and enforce quotas across instances. Account settings show daily usage. A preview stores only metadata and a digest on the server. Preview text remains in the browser until saved or discarded.
- The Gemini SDK performs structured extraction and a second independent semantic review. Each call permits one retry for an invalid schema or JSON. HTTP errors and timeouts fail explicitly. The original text goes to Google for both steps. Remove sensitive data before submission.
- Python recovers exact source spans even when a model changes whitespace, case or punctuation. Confirmation requires a supporting semantic verdict, lexical and numeric checks, and no detected conflicts. Unsupported details are downgraded. A claim with no recoverable source is discarded. An applicable category without evidence becomes missing. All quotations are slices of the original. Semantic review and English-language patterns can still make mistakes. Check the evidence before sharing.
- Each applicable category averages its own items. Confirmed scores 1, unclear 0.5 and missing 0. The weighted mean uses scope 25, features 25, deadline 15, budget 10, responsibilities 10 and acceptance 15. Divide by the sum of applicable weights, multiply by 100 and round to one decimal. Missing decisions remain visible independently. Readiness measures completeness.
- `POST /api/v1/projects` accepts `{analysis_id, preview, title}`. The server checks the owner, digest, one-hour expiration and single-use approval. One transaction writes the project, decisions, questions, brief, history and approval. Saving a preview never calls the model again.
- Project updates require the current revision. Stale edits receive 409. Requirements retain the original AI text and status. PostgreSQL computes the effective status from the optional user override. Manual edits are marked and the original quotes remain available. Answering a question does not infer a decision.
- Reanalysis uses the immutable request. Each run has its own raw validated result and model identifier. Earlier runs also preserve the workspace as it was before reanalysis. The current workspace retains edited items, answered questions, checklist work and changed brief sections. Exact category and normalized AI text determine item matches. Different model phrasing can leave a related new item for manual review. Deleting a project cascades through its versions.
- Access and rotating refresh JWTs use HTTP-only cookies with SameSite Lax and Secure in production. Session state is checked on protected requests. Logout revokes the session, and password change revokes other sessions. State changes require `X-BriefReady: 1`, with origin checking and credentialed CORS limited to the configured frontend. The password recovery form explicitly reports HTTP 501 until email recovery is implemented.

## Layout

```text
.github/workflows/ci.yml
backend/
  app/
    api/routes/           health, auth, analysis, projects, requirements, brief
    core/                 configuration, JWT sessions, ownership checks
    database/             SQLAlchemy base, pooled sessions
    models/               users, sessions, usage, projects, analysis runs,
                          requirements, questions, project briefs
    schemas/              API and Gemini schemas
    services/             extraction, evidence, scoring, brief and persistence
    utils/                source normalization and offsets
    main.py
  alembic/versions/       initial PostgreSQL migration
  tests/                  Pytest suite and isolated browser fixture
  smoke.py                opt-in configured-service verification
  requirements*.txt       deployment and test dependencies
frontend/
  config/svelte.config.js Vercel adapter settings passed to the Kit 3 Vite plugin
  src/
    lib/                  API client, components, state, types and utilities
    routes/               landing, authentication, protected workspace, API proxy
  static/                 brand mark
  e2e/                    Playwright browser flows
  vercel.json
render.yaml
```

## Verification

Create an isolated PostgreSQL database whose name ends in `_test`. The suite migrates it and creates test accounts. It does not drop the database. The browser suite starts both servers and requires ports 5173 and 8000 to be available. Its separate test entry point substitutes the bakery extraction fixture only. The deployed API has no fixture mode.

### PowerShell on this machine

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg://briefready:$(Get-Content .local/pw)@127.0.0.1:55438/briefready_test"
$env:PATH = "$(Resolve-Path backend/.venv/Scripts);$env:PATH"
Set-Location backend
python -m pytest -q
python -m alembic check
python smoke.py
Set-Location ../frontend
npm.cmd run check
npm.cmd test
$env:PUBLIC_API_BASE_URL = '/api/v1'
$env:API_ORIGIN = 'http://127.0.0.1:8000'
$env:CHROME_CHANNEL = 'chrome'
npm.cmd run build
npm.cmd run e2e
```

For a fresh checkout set `TEST_DATABASE_URL` to your own isolated test database and install Chromium with `npx.cmd playwright install chromium` if Chrome is unavailable. Omit `CHROME_CHANNEL` for Playwright's Chromium.

### Linux and macOS

```bash
export TEST_DATABASE_URL='postgresql+psycopg://USER:PASSWORD@HOST/briefready_test?sslmode=require'
cd backend
source .venv/bin/activate
python -m pytest -q
python -m alembic check
python smoke.py
cd ../frontend
npm run check
npm test
export PUBLIC_API_BASE_URL=/api/v1
export API_ORIGIN=http://127.0.0.1:8000
npm run build
npx playwright install chromium
npm run e2e
```

### Live integration check

On a migrated, disposable Neon branch, configure the backend with real Gemini credentials and run `python smoke.py --live` from `backend/` in the virtual environment. This sends the bakery sample to the configured model and may incur charges. It verifies source grounding, the absence of a project before approval, the saved original in a separate database session, run history and deletion. It removes the temporary user in a cleanup block. The plain `python smoke.py` never calls a configured model.

## Deployment

1. Push the repository to your chosen GitHub remote. The Actions workflow provisions a PostgreSQL service, runs Pytest, checks the migration, checks Svelte, runs Vitest, builds for Vercel and exercises the production preview in Chromium.
2. Import the repository in Vercel with `frontend` as the root. Set the public API path to `/api/v1` and set `API_ORIGIN` to the Render HTTPS origin. Use Node 24. The [SvelteKit 3 configuration](https://svelte.dev/docs/kit/migrating-to-sveltekit-3) is passed through Vite. On plain Windows the local build skips Vercel packaging because directory symlinks require additional OS permissions. Linux CI and Vercel use the adapter.
3. Review the [Render Blueprint](https://render.com/docs/blueprint-spec) in `render.yaml`. It selects a paid web service with a pre-deploy migration. Set the four prompted variables for the Neon connection, model, Gemini key and exact Vercel origin. Render generates a signing secret. Check service naming and cost before applying. The health check is `/api/v1/health`.
4. Test the deployed origins with a fresh account. Verify cookies, an actual Gemini preview, project readback after reloading, reanalysis and logout. Run the live integration check separately on a disposable database. Connect a recovery email provider before offering password reset.
