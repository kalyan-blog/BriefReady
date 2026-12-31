# BriefReady AI

**Clarify Before You Create.** An evidence-linked requirements review tool for small software teams.

[Open the app](https://brief-ready-iota-indol.vercel.app) · [Source](https://github.com/kalyan-blog/BriefReady) · [Printable judge guide](BriefReady-judge-guide.pdf) · [Three-minute demo](DEMO_SCRIPT.md) · [Production checks](../PRODUCTION_READINESS.md)

**Team Revengers** · SNS College of Engineering

Kalyanakumar M (lead), Kamalaksha S, Kabilan M and Kamalesh S

## Short pitch

BriefReady AI helps teams decide what to ask before they start building. Paste a client message, inspect the source behind each requirement and turn unresolved scope, dates or costs into specific questions. Save the agreed work as a checklist and an editable project brief.

## Problem

A bakery wants an online menu and says “maybe online payments later.” Two team members can read that sentence and estimate different projects. A deadline can sound definite until the next line changes it. Teams need a quick way to find those disagreements before promising a price.

## How it works

Gemini extracts individual decisions and checks their supporting text in a separate pass. Python matches quotations against the source and looks for contradictions, exclusions, weak wording and inconsistent numbers. The workspace groups the results into confirmed, unclear and missing items across scope, features, budget, deadline, responsibilities and acceptance criteria.

Reviewers can inspect the original wording, change a decision, copy the outstanding questions and save the resulting plan. The score measures how much of the brief has been settled. Users can revisit earlier runs and distinguish a human edit from the original suggestion.

## What we built

- SvelteKit and TypeScript serve the interface on Vercel. The same-origin API proxy keeps browser cookies first-party.
- FastAPI on Render coordinates the analysis and session checks. SQLAlchemy and Alembic manage projects and history in Neon PostgreSQL.
- Direct Gemini Flash-Lite handles extraction and verification. Server-side quotas, cooldowns and versioned preview reuse limit repeat calls.
- Playwright, pytest, Vitest and GitHub Actions cover the application. See [the test record](../DEMO_VERIFICATION.md) for the separate production and local integration results.

## Evidence and lessons

Three different requests went through the live website. On the initial run, all 23 displayed excerpts matched the original documents at their recorded positions. The sparse inventory request generated five questions. The bakery request had conflicting price and schedule instructions, and the system left those decisions open. Those checks establish traceability on a small sample. Reviewers still decide whether a claim is accurate.

We found that “Include a portfolio gallery” could lose its evidence match against “portfolio gallery.” We tightened the matching rules and added regression tests for optional features, input handoff dates and changing years. We also fixed a case where a final period reset an answered question.

## Judge access

[Register a personal account](https://brief-ready-iota-indol.vercel.app/register) using your own unique password. Use synthetic text only. The public site currently has no password recovery email or one-click demo option. The presenter can use an existing personal session and the [sample script](DEMO_SCRIPT.md) without sharing credentials. Allow time for the free backend to wake before presenting.

## Next steps

Enable and verify the managed login, recovery and live feed on the hosted backend. Evaluate the evidence checks on a larger, human-labelled set of briefs, especially multiple milestones and conditional scope. The current verification uses a free-tier configuration. No billing upgrade is required for this walkthrough.
