# CLAUDE.md — Booksy Hardware Hub

Read this in full before touching code. This is the single source of truth for scope, schema decisions, and API/route contracts for this session and all future ones.

## Stack
- **Backend:** Python + FastAPI, SQLModel, SQLite (file-based, per brief's portability guidance).
- **Dependency management**: uv
- **Frontend:** Vue.js 3 + Vite, Pinia (state), vue-router.
- **Auth:** JWT, issued on login; no self-service signup (see Non-Goals). Logout is client-side only — the SPA discards the stored token; no server-side session state exists to invalidate, so there is no logout endpoint.
- **AI:** Semantic Search pillar only — one function sends the query plus the current hardware list (`id`, `name`, `brand`, `status`) to an LLM, asks for a JSON array of matching `id`s back, and parses that response defensively against malformed/non-JSON output. No embeddings, no vector cache, no keyword fallback.

## Seed Data — Handling Duplicate `id: 4`
The seed JSON has two records sharing `id: 4` ("SAMSUNG Galaxy S21" and "Duplicate ID Test Laptop"). We do **not** treat the seed `id` as our primary key.
- DB schema: `id` = autoincrement integer PK (DB-generated, guaranteed unique).
- `legacy_id` = nullable integer column storing the original seed `id`, **not** unique — both id:4 rows import cleanly with new PKs (e.g. 4 and 12) and identical `legacy_id: 4`, preserving traceability to the source file without collision. This is a genuine PK collision, not a data-quality judgment call, so it's the only seed handling in scope.
- Everything else in the seed loads as-is: `"Appel"` stays `"Appel"`, `status: "Unknown"` stays whatever string it is (no 4th enum value), no import report. The one exception is a type constraint, not cleaning: dates that don't parse to a valid date are stored as `NULL` rather than crashing the import.

## Scope — Three Pillars
1. **Management Engine (Admin & Users):** admin can add/delete hardware and set repair status (no edit — see Non-Goals); admin-only account creation (sole path to system access); login; dashboard list with sort/filter.
2. **Rental Engine (Business Logic):** Rent/Return flow with guards — cannot rent a non-`Available` device, cannot return a device not currently `In Use`. States: `Available ↔ In Use`, `Repair` set only by admin.
3. **AI-Native Layer — Semantic Search:** natural-language query over inventory (e.g. "something to test a mobile app on" → phones), returns ranked results. This is the *only* AI feature in scope for this build.

## Explicit Non-Goals
- Editing existing hardware records (add/delete only — not in the brief)
- Self-service signup, password reset, or email flows
- Multi-tenant / multi-org support
- Device image/file uploads
- Push notifications
- Mobile-responsive polish beyond wireframe fidelity
- Chat-based "Smart Assistant" or "Inventory Auditor" AI modes
- Payments/billing
- User-facing audit-log UI (legacy_id is internal traceability only)
- Roles beyond Admin / User

## API Surface

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/login` | public | Authenticate, returns JWT |
| GET | `/api/health` | public | Liveness probe (JSON), distinct from the SPA catch-all |
| GET | `/api/me` | user | Current user identity (id, email, role) — needed by the SPA for admin/user routing and to filter My Rentals client-side |
| GET | `/api/hardware` | user | List hardware; query params for sort/filter |
| GET | `/api/hardware/:id` | user | Single device detail |
| POST | `/api/hardware` | admin | Create device |
| DELETE | `/api/hardware/:id` | admin | Delete device |
| POST | `/api/hardware/:id/repair` | admin | Set explicit status: body `{"to": "Repair"}` or `{"to": "Available"}` — never a bare toggle, so it's idempotent under a double-click or two concurrent admins. POST for consistency with `/rent` and `/return`, and to match ui-map.md and the brief. |
| POST | `/api/hardware/:id/rent` | user | Rent device (guarded) |
| POST | `/api/hardware/:id/return` | user | Return device (guarded) |
| GET | `/api/users` | admin | List accounts |
| POST | `/api/users` | admin | Create account (only access-provisioning path) |
| POST | `/api/search` | user | Natural-language query → `{"ids": [int]}`, ranked. Frontend resolves ids against the already-loaded hardware list (same pattern as My Rentals), not a returned hardware payload. Renamed from `/api/ai/search` to match ui-map.md and the brief. |

## Frontend Routes / Components
- `/login` → `LoginView` — `LoginCard`, `EmailInput` (domain validation, inline error), `PasswordInput`
- `/dashboard` → `DashboardView` — `Sidebar`, `AiSearchBar`, `DataTable` (Device Name/Brand/Purchase Date/Status columns, Rent action), `StatusBadge`, `RentButton`
- `/my-rentals` → `MyRentalsView` — `Sidebar`, `DataTable` (same columns as Dashboard, Return action instead of Rent). No dedicated endpoint: filters the hardware list already fetched by `useInventory` client-side, `assigned_to == current user` (from `/api/me`).
- `/admin` → `AdminView` — `Sidebar`; tab-based: **Hardware tab** (`DataTable`, same columns as Dashboard, Repair/Delete actions only — no Edit; `AddDeviceModal`), **Users tab** (`DataTable` of accounts; `UserFormModal` to create one)
- Shared: `Sidebar.vue`, `StatusBadge.vue`, `Toast.vue`, `AuthGuard` (route guard, admin vs user), `DataTable.vue` (generic table — `columns` prop + row-actions slot, reused across all four call sites above — Dashboard, My Rentals, Admin Hardware tab, Admin Users tab — rather than built as separate table components)
