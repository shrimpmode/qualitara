# Node.js/React Fullstack Engineer — Take-Home Prompt (Shareable / Candidate-Facing)

Thanks for continuing with the process. This exercise is designed to look like the real work you'd be doing in this role: building a **self-service partner onboarding flow** as a vertical slice across a backend (ideally Node.js — see below), a React frontend, and PostgreSQL.

We care far more about **senior engineering judgment** than about completeness. A smaller, correct, well-reasoned slice beats a broad one that's half-broken.

### ⏱ Scope & time

- **Budget your effort to 4–6 hours of focused work.** This is a deliberate cap, not a target to exceed. Part of what we're evaluating is how you prioritize under a real constraint.
- If you run out of time, **stop and document** what you'd do next in the README rather than rushing a broken feature.
- You don't need to build everything below to do well. Build a coherent vertical slice and be explicit about what you deferred and why.

### 🤖 AI use

**AI tools (Claude, Copilot, Cursor, etc.) are encouraged.** This is how the team actually works. We are not testing whether you can write code without AI — we're interested in _how you direct, review, and verify it_.

Because of that, an **AI interaction log is a required deliverable** (see below). A missing, sanitized, or obviously one-shot AI log is a meaningful negative signal — it tells us less about your judgment than a messy, honest one would.

### 🧩 The problem

A B2B platform lets partner companies onboard themselves — connect an external system, validate that the connection works, and go live — with little to no manual back-office involvement. Today that process is slow and human-driven; the goal is to make it self-service.

You'll build a slice of that: a **resumable, multi-step onboarding wizard** backed by your backend API and PostgreSQL, with a mock external "Provider" integration that the partner must validate before going live.

**The onboarding flow (3 steps):**

1. **Details** — the partner enters their company name plus the credentials for their external Provider account (`accountId`, `apiKey`).
2. **Validate integration** — the backend calls the Provider to validate those credentials and pull back the partner's available items. The partner sees the live status of this check.
3. **Review & go live** — the partner reviews what was found and submits to go live. On success, the onboarding session is marked complete and the partner's account is "live."

A partner can **leave the flow at any point and come back later** — reloading the page must resume them at the correct step with their prior input intact.

### ✅ What to build

**Backend (Node.js preferred — your strongest stack allowed)**

- Ideally a Node.js service (**Express, Fastify, or NestJS; TypeScript strongly preferred**) exposing a small REST API for an onboarding **session**. If you're not comfortable enough in Node.js to show your best work, use the backend stack you're strongest in (Python, Go, Java/Kotlin, Ruby, .NET, etc.) — a well-built slice in your best stack beats a struggling one in ours. Tell us in the README which stack you picked and why.
- Endpoints to: create/resume a session, submit each step, trigger integration validation, and finalize ("go live").
- **PostgreSQL** persistence with a real schema and **migrations** (your stack's standard tooling — e.g., Prisma Migrate/Knex for Node, Alembic for Python, Flyway/Liquibase for JVM). Session and step state must survive a server restart and be resumable.
- The **integration-validation** step must be **idempotent and safe to retry**, and must handle the Provider's realistic failure modes gracefully (see the mock spec below).
- The **go-live** transition must be **consistent** — no partial / half-committed state if something fails midway.

**Frontend (React)**

- A **multi-step wizard** UI for the three steps above.
- **Progress tracking** and **resume**: if the user reloads mid-flow, they continue from the right step with their data intact.
- Clearly surface the integration-validation states (`pending` / `valid` / `invalid` / `unavailable`) to the user, including a way to retry.
- Sensible state management and data fetching for the scope — your call, but be ready to explain it.

**Cross-cutting**

- A clear **API contract** and **type safety** across the stack (your approach — DTOs, codegen, shared types, OpenAPI, etc.).
- **Idempotency**: submitting the same step or "go live" twice must not corrupt state or create duplicates.
- **Automated tests** that actually run (see "How we evaluate").

### 🔌 The mock Provider

So you don't burn time inventing an external system, here's the contract for the Provider your validation step calls. **Implement it however you like** — an in-process fake, a tiny mock server, WireMock, etc. What matters is that your code handles each response below.

`POST /provider/validate` — Request: `{ "accountId": "...", "apiKey": "..." }`

The Provider can respond in any of these ways, and your validation step must handle all of them:

| Provider response                                                | Meaning                          | Your system should…                                             |
| ---------------------------------------------------------------- | -------------------------------- | --------------------------------------------------------------- |
| `200 { "status": "valid", "items": [...] }`                      | Credentials good, items returned | Mark integration valid; persist the items; allow advancing      |
| `200 { "status": "partial", "items": [...], "warnings": [...] }` | Some items returned, some failed | Surface the warnings; let the partner decide whether to proceed |
| `200 { "status": "invalid", "reason": "..." }`                   | Bad credentials                  | Mark invalid; show the reason; allow re-entry                   |
| `503` / timeout / no response                                    | Provider temporarily unavailable | Treat as transient; allow a safe retry; do not corrupt state    |

Wire your mock so you can exercise each path (e.g. special credential values that trigger each response). Document how to do that in the README.

### 🚫 Explicitly out of scope

Skip these so they don't eat your budget. We won't penalize their absence:

- **Auth / login** — assume a single trusted partner; a hardcoded identity is fine.
- **Real third-party integrations** — the mock Provider above is all you need.
- **Production infra** — no Docker multi-stage builds, Kubernetes, or CI required. Local run is fine.
- **Visual polish** — function over form. Unstyled-but-clear beats pretty-but-broken.
- **Advanced automation / "AI crawl" type features** — not part of this exercise.

### 📦 What to submit

Reply **directly to the recruiter's email** with a link to a **public GitHub repository** containing:

1. **The code** — backend, frontend, and migrations, in a repo we can clone and run.
2. **`README.md`** covering: how to run it locally (DB setup, env vars, commands); your key **assumptions** and **design decisions** with the **trade-offs** you weighed; what you **deliberately deferred** and why; and what you'd do with another day.
3. **An AI interaction log** — an `ai-log/` directory or `AI_LOG.md` with **as much detail and history as possible**: the actual prompts and the model's responses (raw is fine — unedited is better than tidy); where you **accepted, rejected, or redirected** the AI and why; and a short reflection naming **specific moments** where you caught the AI being wrong or chose to override it.
4. **Tests** that run, with a one-line note in the README on how to run them.

Please make sure the repo is **public** and that the README + AI log are committed before you reply.

### 🔎 How we evaluate

At a high level, we're looking at:

- **Correctness & engineering judgment** — does it work, and are the decisions sound for a senior engineer?
- **State handling** — is the session genuinely resumable, and are step submission and go-live idempotent and consistent?
- **Integration resilience** — does the validation step handle the Provider's failure modes (invalid / partial / unavailable) safely and retryably?
- **Type safety & API contract** — how well do the frontend and backend agree on the shape of data?
- **Test quality** — meaningful tests on the parts that matter (state machine, validation failure modes, the wizard flow), not coverage farming.
- **Communication** — a README that explains the _why_, and an AI log that shows how you work.

We don't expect perfection in 4–6 hours. We expect to see how a senior engineer reasons, prioritizes, and ships a correct slice.

Good luck — we're looking forward to seeing how you think.
