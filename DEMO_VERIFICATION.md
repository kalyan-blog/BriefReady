# BriefReady AI • Demo verification

**31 December 2026** · [Live website](https://brief-ready-iota-indol.vercel.app) · [Sign in](https://brief-ready-iota-indol.vercel.app/login) · [Render health](https://briefready-j36w.onrender.com/api/v1/health) · [Vercel proxy](https://brief-ready-iota-indol.vercel.app/api/v1/health)

**Use a personal account for the public demo.** The login page did not offer a demo session and password recovery returned 501. See [production readiness](PRODUCTION_READINESS.md) for the configuration gap, [the submission kit](docs/HACKATHON_SUBMISSION.md) for the pitch and [the presenter script](docs/DEMO_SCRIPT.md) for the timed walkthrough.

## Production Chrome walkthrough

These tests used the deployed Vercel origin and its API proxy. Two isolated QA accounts allowed owner checks without using other customers' data.

| Surface | Observed behavior |
| --- | --- |
| Public navigation | Home, login, register and forgot-password pages returned 200. Feature, workflow and about links resolved to existing sections. |
| Registration and login | Registration returned 201 and opened an empty dashboard. Duplicate registration returned 409, invalid password 401 and valid login 200. |
| Session security | Access and refresh cookies were Secure, HttpOnly, SameSite=Lax and scoped to `/api/v1`. Rotation rejected an old refresh token with 401. Logout returned 204 and both revoked credentials returned 401. Guests were redirected. |
| Account settings | Name and evidence preference persisted after reload. Password changed twice, restoring the original test password. A prior session was rejected. |
| Request and ownership checks | Wrong origin and missing required header each returned 403. A second account received 404 for the project, brief, history, title update and requirement edit. Guests received 401. |
| Analysis | Loaded and cleared an example, pasted three requests, previewed, named, saved and reloaded each project. All three saves returned 201. A repeated complete request returned `reused=true`. |
| Project and requirements | Search, no-results state, sort, rename, status filter, source highlighting, quotes, edit, manual status override and QA requirement deletion worked. QA project deletion returned 204. |
| Review | Checked a deliverable, answered a question, copied checklist and open questions. Cancelled a brief edit, saved another, and copied the brief. Reanalysis returned 200 and preserved the objective and edited requirement. The original state was visible in History. |
| Database | Read back the three saved scores, original requests and first runs in Neon PostgreSQL. The reanalyzed project had two runs, a persisted checklist and its edited brief. A punctuation-only change reset one answer in the baseline build. See fixes below. |
| Demo and reset | Demo metadata was null, so public demo login is **NOT TESTED**. A separate retry on the fully loaded recovery form reproduced 501 and displayed the configuration message. No message was sent. Inbox recovery is **NOT TESTED**. |
| Live feed | Authenticated feed response had `enabled=false`. Production Function and Realtime delivery are **NOT TESTED**. |

## Three live requirement documents

Initial browser run with `gemini-3.5-flash-lite`. Each analysis returned HTTP 200 with `reused=false`. All 23 returned quote offsets selected exactly the reported substring. The score is a readiness estimate and the document labels describe the inputs. Model output can change between runs.

| Request | Time | Score / 100 | Confirmed | Unclear | Missing | Questions | Matching quotes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete | 3,544 ms | 76.2 | 4 | 7 | 0 | 7 | 11/11 |
| Incomplete | 2,969 ms | 43.8 | 2 | 1 | 4 | 5 | 3/3 |
| Ambiguous | 3,269 ms | 45 | 0 | 9 | 1 | 10 | 9/9 |

### Complete • Alder Studio

> Build a marketing website for Alder Studio with a portfolio gallery, team bio page, and contact form. Include mobile-responsive layouts and WCAG AA contrast. Deliver by October 15, 2027. Approved budget is $4,000 USD. Alder Studio supplies final copy and photography by September 20, 2027. Acceptance requires the contact form to email studio@alder.example and all six pages to pass Lighthouse accessibility >= 90.

The input covers all six categories. The initial build was too conservative on the portfolio wording and treated an asset handoff as another possible delivery date.

### Incomplete • Inventory

> Build a simple inventory dashboard for our two retail shops so staff can track stock levels and get low-stock alerts.

The dashboard and stock tracking were confirmed. The system surfaced four categories with missing details instead of supplying values.

### Ambiguous • Bakery

> Build a bakery website with an online menu and maybe online payments later. I do not need a mobile app. Make it modern and fast, ready soon. Budget is $1,500 USD, or actually finance capped it at $1,100 USD. Finish in 3 weeks, or by next Friday.

The conflicting budgets and deadlines remained unresolved. Tentative checkout and the excluded mobile app were never confirmed on the initial run.

## Corrections and rerun

[Code revision 6225459](https://github.com/kalyan-blog/BriefReady/commit/6225459e4349d3d0902ea034a055d5719ab10d50) addresses the following cases.

- Accept a supported noun phrase when the model prepends “Include a” or “Add”. Keep the original word order and number checks.
- Separate an optional second feature from a firm first one. Distinguish an asset handoff from delivery and compare the year of each date.
- Retain answered state when the quoted requirement only gains or loses a final period. Keep saved previews tied to the analysis version.
- Preserve the login path of existing Argon2 accounts after enabling Neon Auth and prevent duplicate upstream signups. Only publish a short validated deployment revision on health checks.

### Production retest on `6225459e4349`

Both health endpoints reported the release revision. All three previews came through the public browser flow with `reused=false`, HTTP 200 and zero browser errors or failed requests. The account usage response showed seven attempts, zero failures and one cache hit up to this point.

| Request | Time | Score / 100 | Confirmed | Unclear | Missing | Questions | Matching quotes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete | 4,988 ms | 96.2 | 10 | 1 | 0 | 1 | 11/11 |
| Incomplete | 3,911 ms | 43.8 | 2 | 1 | 4 | 5 | 3/3 |
| Ambiguous | 3,512 ms | 63.9 | 1 | 8 | 0 | 8 | 9/9 |

The portfolio gallery, contact form, launch date and input handoff were confirmed on the complete run. The accessibility target remained open. Inventory alerts and the bakery menu still warranted review. Only the bakery website itself was confirmed in the third request. The two prices, the two deadlines, payments and the mobile exclusion stayed unresolved. These are individual model outputs. The tests for punctuation-only reanalysis and switching authentication providers were deterministic local regression tests.

The release still returned null demo metadata on both origins, a disabled feed for a signed-in user and 501 on the recovery form.

A final repeat returned the 96.2 preview with `reused=true`. Saving returned 201, the answer and edited objective survived reload, the history contained the first run and deleting this QA project returned 204. Logout returned 204. Both new QA identities were then removed after verifying their generated passwords, creation window, names, provider absence and exact remaining synthetic projects. No pre-existing user was removed.

## Browser diagnostics

Chrome tested public pages at 390×844, 768×1024 and 1440×900. All 12 page and viewport combinations fit horizontally. The dashboard, settings, analysis, preview, project, checklist, questions, brief, history and project list also fit at widths 390, 768 and 1440 with height 900. A separate mobile walkthrough opened the navigation drawer, filtered by update date and category, cancelled an edit, reloaded the saved brief and opened an earlier version. It repeated refresh and logout revocation checks with no failed requests or console errors. No broken destination or uncaught page exception was observed on the exercised routes.

Public navigation and the analysis flows had no failed network requests. Auth tests recorded expected 401 responses and a navigation-cancelled `GET /auth/demo`. A separate demo check returned 200 with null. The recovery 501 was a real service failure. Physical devices and other browser engines are **NOT TESTED**.

## Local regression evidence

Seven new cases reproduced failures before the fixes. After corrections and the additional coverage, isolated regression output included the following results.

```text
ruff check              All checks passed!
ruff format --check     53 files already formatted
pytest -q               64 passed, 1 warning in 4.52s
alembic check           No new upgrade operations detected.
npm run check           svelte-check found 0 errors and 0 warnings
npm run lint            exit 0
npm test                Tests  9 passed (9)
npm run build           exit 0 (root build 2.03s + 1.55s)
npm run e2e             3 passed (14.1s)
npm run e2e:live        1 passed (33.8s)
```

The backend tests used isolated PostgreSQL. The warning was a Starlette TestClient deprecation. The Windows root build emitted `adapter_missing` because the [configuration](frontend/config/svelte.config.js) selects the Vercel adapter on its hosting platform. The actual Vercel build reached READY. The three browser tests used fixture extraction. The separate live browser test used the local app connected to real Neon services. It verified demo sign-in, sample approval, editing, history, deletion, sign-out and a signed feed update in a second tab. Public availability is tracked separately above. See [the test commands](README.md#23-testing-and-verification) and [CI workflow](.github/workflows/ci.yml).
