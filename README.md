# Booksy Hardware Hub

Internal tool for Booksy employees to manage, rent, and maintain company equipment. Built for the AI-Native Hardware Hub recruitment task.

## Setup

### Backend

1. Copy `.env.example` to `.env` and fill in the required values (`JWT_SECRET`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` — see the comments in `.env.example` for what each does and which are optional).
2. Run the API with [uv](https://docs.astral.sh/uv/):

```bash
uv run --env-file .env uvicorn app.main:app --reload
```

The first run creates the schema and seeds the one admin account from `ADMIN_EMAIL`/`ADMIN_PASSWORD` (SQLite file at `./data/booksy.db` by default). It does **not** load the hardware dataset — that is a separate, manual step:

```bash
uv run --env-file .env python -m app.scripts.seed_db
```

Run it once. It is not idempotent — there is no upsert or truncate, so running it a second time inserts all 11 seed rows again.

`GEMINI_API_KEY` is optional to start the server, but required for AI search to return real results — without it, `POST /api/search` fails closed to an empty list rather than erroring.

If you hit `SSL: CERTIFICATE_VERIFY_FAILED` locally (common with antivirus/corporate HTTPS scanning), set `DEV_USE_SYSTEM_CERTS=1` in `.env` — see Shortcuts & Hacks for why.

### Frontend

```bash
cd web
npm install
npm run dev      # local dev server
npm run build     # production build (served by FastAPI — see app/main.py)
```

## ✅ Fully Implemented

All three pillars from the brief are built and tested end-to-end (backend pytest suite + live Playwright verification against the real backend and seed data):

1. **Management Engine** — admin login, hardware add/delete/repair-toggle, account creation, dashboard list with sort/filter.
2. **Rental Engine** — guarded Rent/Return flow (`Available ↔ In Use`), race-safe against concurrent requests.
3. **AI-Native Layer** — semantic search over inventory via Gemini.

Full API surface, route contracts, and schema decisions are documented in [CLAUDE.md](./CLAUDE.md) rather than duplicated here.

## ⚡ Shortcuts & Hacks

1. **Seed data loaded as-is, no cleaning/normalization/import report.** Malformed dates (`"22-05-2023"`, DD-MM-YYYY instead of the seed's usual ISO format) become `NULL` — a type constraint, not cleaning. Everything else (`"Appel"` brand typo, `"Unknown"` status, blank brand) stored verbatim.
   - **Why:** Time budget, and the brief doesn't ask for a data-quality/cleaning pipeline — the Technical Guardrails section says to start from the provided JSON seed and lists testing/stack guidance, with no mention of an import-report or cleaning requirement. Treating that silence as room to load the seed as-is, rather than an oversight to fix unprompted, was a judgment call — not something the brief states directly.
   - **Future:** an import report flagging brand typos, non-ISO dates, and unrecognized status values on ingest — surfaced to an admin, not auto-corrected, since some "anomalies" might be real (the future-dated row could be a genuine pre-order, not an error).

2. **Python TLS verification failed for all outbound HTTPS calls in this dev environment (`SSL: CERTIFICATE_VERIFY_FAILED`), silently degrading semantic search to its except-branch empty-array fallback instead of raising.** Root cause: Norton's local HTTPS-scanning root CA is trusted by the OS and curl, but not by Python's `certifi` — a static public-CA bundle with no way to know about a locally-generated root. Every Python HTTPS call in this venv would fail identically, not just Gemini's.
   - **Why:** `truststore.inject_into_ssl()` routes Python's TLS verification through the OS trust store instead of `certifi`'s bundle — the standard fix for this exact class of problem (`uv` hit the identical issue independently and needed `--system-certs`).
   - **Future:** if this recurs across more dev machines, worth a line in setup instructions rather than a per-developer rediscovery.

   Note: this fix is gated behind `DEV_USE_SYSTEM_CERTS` (set only in local `.env`, never in deployment) rather than left unconditional in `app/main.py` — it's a dev-machine-specific fix (Norton's local MITM root), not an app concern, and left unconditional it would silently change TLS trust behavior for every deployment and every future developer regardless of whether they hit this problem. Production keeps `certifi`'s well-defined public-CA behavior untouched.

## ⚠️ Partial / Missing
- **`/admin` route guard is client-side-incomplete.** A non-admin who navigates directly to `/admin` by URL renders the view. The Users tab's fetch 403s, so no account data loads (the tab shows its empty state), but that failure surfaces only as a generic error toast which auto-dismisses after 3 seconds — not a persistent role warning. Once it clears, the screen reads as a working admin panel: the Hardware tab does render the device list (`GET /api/hardware` is user-level) with Repair/Delete controls that fail server-side on click. `AuthGuard` currently drives sidebar link visibility (hiding the nav link avoids a dead-end click) but doesn't stop the route itself from mounting for the wrong role if reached directly. **Confirmed not a privilege escalation:** every admin-only backend route (hardware repair/delete/create, user creation) independently rejects a non-admin JWT — verified live, a non-admin's write actions from this screen fail server-side regardless of what's rendered client-side. Cosmetic/UX gap, not a security one.
- **No admin-facing way to delete a user account.** `POST`/`GET /api/users` cover creation and listing; there's no corresponding delete. Given account creation is the sole path to system access (no self-service signup), the current design only runs that path one direction — revoking access requires a direct DB edit today.
- **Concurrent rent race test (originally test 3 of a proposed 10) — cut, not deferred.** Scoped early as "add back if runway allows"; runway didn't allow, since frontend work and deploy took priority against the session's time budget. The underlying race itself was already fixed at the application layer before this decision (atomic conditional `UPDATE ... WHERE status = 'Available'`, not check-then-set) — what's missing is only the *test* proving it under real concurrent threads against shared SQLite, not a fix for a known-broken behavior.
- **Embeddings + vector retrieval for semantic search — considered, rejected.** Reconsidered mid-build on the reasoning that "semantic" implies vector search; rejected because the inventory is 11 items, small enough to pass to an LLM directly in one call. Embeddings solve a retrieval problem (corpus too large for context) that doesn't exist at this scale, and the brief's own example ("something to test a mobile app on" → phones) is a reasoning task an LLM handles directly, not a nearest-neighbor lookup.

## 🔮 24h Roadmap

1. **Concurrent rent race test** — the one deliberately cut item; the fix it would verify is already shipped, so this is pure test-debt, not a functional gap.
2. **Import report on seed ingest** — flag brand typos, non-ISO dates, and unrecognized status values, surfaced to an admin rather than auto-corrected.
3. **Surface `Hardware.notes`/`Hardware.history` in a device-detail view** — both fields exist and are populated from the seed but aren't shown anywhere in the UI; a tooltip or detail panel is a plausible, scoped stretch goal.
4. **Close the `/admin` route-gate gap** — a non-admin who navigates directly to `/admin` by URL currently renders the view — no account data loads, but the device list and its Repair/Delete controls do, behind only a 3-second error toast rather than a redirect. Confirmed non-exploitable — every admin-only backend route independently rejects a non-admin JWT regardless of what's rendered client-side — but still a confusing/unprofessional screen worth closing with a role check in the route guard alongside the existing auth check.
5. **Admin ability to delete user accounts** — `POST`/`GET /api/users` cover creation and listing, but there's no way to revoke an account once provisioned short of a direct DB edit. A natural extension of the existing account-provisioning capability, and arguably a real gap given account creation is the only access path design — right now that path only runs one direction.
## Session Log

- **Backend foundation and AI search** — 00:45–03:25, 2h40m elapsed. Faster than budgeted despite expanding the test suite from 3 to 9 of the 10 planned scenarios (10th deferred; those 9 scenarios are 19 test functions, 21 cases once parametrisation is counted) and fixing several bugs found mid-build that weren't in the original plan: the rent/return race condition, the `assigned_to` invariant across repair, and the 403/409 ordering issue.
- **Frontend, scaffold through full Dashboard/My Rentals/Admin wiring** — 16:30–18:45, 2h15m elapsed. All flows verified live via Playwright against the real backend and seed data, not just build checks. Included one environment-specific detour (the Norton/truststore TLS fix — see Shortcuts & Hacks) that would have silently broken semantic search without the pre-push wrap-up check catching it via the except-branch symptom rather than an explicit failure.
- **Total: 2h40m + 2h15m = 4h55m** against the brief's ~4-5h target — this is summed on-task time across two separate calendar sessions, not a wall-clock span between them.

## Deployment

Live on Railway: **https://booksy-hardware-production.up.railway.app** (~25 min end to end).

A persistent volume backs the SQLite file, but it was attached through the Railway CLI/dashboard rather than declared in `railway.json`: Railway's config-as-code covers build and deploy settings only and cannot express volumes (their separate Infrastructure-as-Code product, a TypeScript DSL, does support `volume()`/`volumeMounts`). The repo therefore does not describe the full deployed state — `railway.json` read in isolation would suggest the data is ephemeral, and it isn't. Deploys go out with `railway up` from a local working directory, not GitHub sync; `.railwayignore` exists because that CLI path runs with `--no-gitignore`, so `web/dist` (gitignored, but required by the StaticFiles mount) still ships.

Railway MCP (connected via Claude Code's `/mcp`) failed to authenticate — Railway's OAuth broker returned a rate limit on the SDK auth attempt, not a Claude Code or account-specific issue. Rather than wait it out against the deploy time cap, switched to the Railway CLI (`railway login` — browser-based one-time auth, a different path than the MCP broker that rate-limited) for the same platform.

## AI Development Log

**Tooling:** Claude Code for implementation; Claude (chat) for spec-drift/security/edge-case review of every diff before commit.

**Data Strategy:** The seed JSON has two records sharing `id: 4` ("SAMSUNG Galaxy S21" and "Duplicate ID Test Laptop"), so the seed `id` isn't treated as the primary key. `id` is an autoincrement integer PK (DB-generated, guaranteed unique); `legacy_id` is a nullable, non-unique integer column storing the original seed `id`, so both `id: 4` rows import cleanly with new PKs and identical `legacy_id: 4`, preserving traceability without collision — a genuine PK-collision fix, not a data-quality judgment call. Everything else in the seed loads as-is (`"Appel"` stays `"Appel"`, `"Unknown"` status stays as a string, blank brand stays blank) — no cleaning pipeline, no import report. That part *is* a judgment call rather than a brief requirement: the brief's Technical Guardrails say to start from the provided JSON seed and don't ask for an import-report or cleaning step, and time budget made loading as-is (rather than fixing unprompted) the reasonable read of that silence — see Shortcuts & Hacks #1. The one exception is a type constraint, not cleaning: dates that don't parse to a valid date are stored as `NULL` rather than crashing the import.

**Prompt Trail:** [docs/prompt-trail-backend.md](./docs/prompt-trail-backend.md), [docs/prompt-trail-frontend.md](./docs/prompt-trail-frontend.md).

These are the two execution contexts — the sessions that wrote the code. The prompts they received were drafted in a separate planning thread, which isn't included here: it's a personal career-planning conversation that this project happened to sit inside, so it also contains CV drafts and notes on other applications. Nothing about the code's provenance is missing from it — every prompt that produced code is reproduced verbatim in the two trails above, which are the clean copies, not summaries.

**The Corrections:**

1. **Security — hardcoded JWT secret fallback.** First pass had `JWT_SECRET` default to a hardcoded string (`"dev-secret-change-me"`) when the env var was unset, instead of failing loudly. This mattered because the repo is public per the submission requirements: a forgotten env var at deploy time would leave the token-signing secret readable in source, letting anyone forge a valid admin JWT. Caught before deploy, in review, by checking the fallback against the "fail closed" principle already applied elsewhere in the codebase (bearer-only auth, generic login error, timing-safe dummy hash) — a missing signing secret with a visible default fails *open*, the more serious of the two failure directions. Fixed to raise at startup if the env var is missing.

2. **Correctness/scope discipline — `assigned_to` modeled as a foreign key.** First pass modeled `Hardware.assigned_to` as a FK to `users.id` rather than a plain string. Surfaced as a chicken-and-egg problem while seeding: the seed's `assignedTo: "j.doe@booksy.com"` couldn't resolve because no user table was seeded yet. The root cause wasn't seed ordering — the FK design contradicted the rental spec already agreed elsewhere (`/rent` sets `assigned_to` to the caller's *email*, `/return` clears it — always a string, never a user ID). Fixed by reverting to `assigned_to: str | None`, with seed data copying the email across directly. Logged as the 2nd occurrence of the same pattern (the earlier one being a `Role` enum proposed in place of an `is_admin: bool`) — the recurring shape being added relational complexity (a FK, an enum, a new table) where the spec already calls for a plain field: it reads as "more correct" in isolation but costs more to build and risks quietly contradicting a decision already locked in elsewhere.

3. **Frontend robustness — auth bootstrap's blanket catch.** First pass had the auth store's bootstrap `init()` wrap the `/api/me` rehydration call in a blanket `catch { clearToken() }`, treating a token-invalid 401 identically to a network error or a 5xx. This meant a user with a perfectly valid token who reloaded during a backend restart or a flaky connection would be silently logged out, same as someone with an actually-expired token. Caught in review by tracing what `request()` actually throws (any non-ok status, plus native `fetch` failures) against what `init()`'s catch block could distinguish (nothing — it inspected no properties of the error). Fixed in two parts: `client.js`'s `request()` now attaches `err.status` to every thrown error, and `init()`'s catch narrows to `err.status === 401` specifically — any other failure leaves the token alone and lets a later real API call surface the problem instead of logging the user out for a transient hiccup.
