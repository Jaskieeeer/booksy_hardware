# ui-map.md — Booksy Hardware Hub

Companion to CLAUDE.md. Maps routes and components to the wireframes, and records every place the build knowingly diverges from them.

## Routes

| Route | View | Access | Note |
|---|---|---|---|
| `/login` | `LoginView` | Public (unauthenticated only) | Credential check only — no domain validation here (see Deviation 5). Redirects to `/dashboard` if already logged in. |
| `/dashboard` | `DashboardView` | Any authenticated user | Default landing page post-login; full hardware list + AI search. |
| `/admin` | `AdminView` | Admin only | Gated by `AuthGuard`; nav link itself hidden from non-admins (Deviation 8). Tab-based: Hardware tab (device list, Repair/Delete, Add Device) and Users tab (account list, create) — see Deviation 9. |
| `/my-rentals` | `MyRentalsView` | Any authenticated user | Same hardware data as `/dashboard`, filtered client-side to the current user's assigned devices. |

## Components

| Component | Purpose |
|---|---|
| `LoginCard` | Centered auth card shell — logo, heading, form. |
| `EmailInput` | Email field on the login form. Plain input; domain format is not validated here (see Deviation 5). |
| `PasswordInput` | Password field on the login form. |
| `Sidebar` | Persistent left nav — Hardware List, My Rentals, Admin Panel (conditional), Logout in the footer. |
| `AiSearchBar` | "Ask AI..." input on the dashboard; submits the query to `POST /api/search`. |
| `DataTable` | Generic table — driven by a `columns` prop and a row-actions slot, one component reused four ways rather than built per-view. **Dashboard:** Device Name, Brand, Purchase Date, Status, Rent action (disabled on non-`Available` rows). **Admin › Hardware tab:** same columns, Repair/Delete actions only, no Edit (Deviation 4). **Admin › Users tab:** Email, Role columns, no row actions; paired with `UserFormModal` to create an account (Deviation 9). **My Rentals:** same as Dashboard, Return action instead of Rent — no separate fetch, filters `useInventory`'s already-loaded list client-side to `assigned_to == current user` (from `/api/me`); shows the wireframe's "You don't have any active rentals" empty state when that filtered list is empty. |
| `StatusBadge` | Colored pill for `Available` / `In Use` / `Repair`. |
| `RentButton` | Triggers `POST /api/hardware/:id/rent`; disabled when the device isn't `Available`. Used inside `DataTable`'s row-actions slot on Dashboard. |
| `ReturnButton` | Triggers `POST /api/hardware/:id/return`. Used inside `DataTable`'s row-actions slot on My Rentals. |
| `AddDeviceModal` | "Add New Device" form — Name, Brand, Purchase Date (see Deviation 1). |
| `UserFormModal` | "Add User" form — Email, Password, Admin toggle. Domain check (`@booksy.com`) is server-side only, per Deviation 5 — the form just submits and surfaces the 400 on failure. |
| `Toast` | Transient confirmation/error notifications (rent, return, add, delete). |
| `AuthGuard` | Route guard distinguishing admin vs. user; drives which sidebar links render and which routes are reachable. |

## Kept from the wireframe as-is
- Sidebar shell (Hardware List / My Rentals / Admin Panel / Logout layout)
- Table-centric dashboard — no card/grid alternative
- Status badges (`Available` / `In Repair` / rented-state styling)
- Rent button disabled on unavailable items
- Logout placed in the sidebar footer
- The AI search bar itself, as a UI element (its wiring changes — see Deviation 6)
- My Rentals as a standing nav item — it appears on every wireframe screen (images 3, 4, 5), not just the AI-search one, so it isn't tied to which AI-native pillar got picked and was never a candidate for removal

## Deviations, with reasons
1. **Dropped Serial Number / Category entirely — not just as table columns, but from the schema and the Add Device form.** The seed dataset (`booksy_brief.pdf`) has no `serialNumber` or `category` field, and CLAUDE.md's seed-handling rule is to load the seed as-is rather than inventing data. Carrying two columns that only ever get populated for admin-created rows added schema surface with no real use in this build, so Add Device captures Name, Brand, and Purchase Date only.
2. **"Purchase Date" label instead of "Date Added."** The seed's actual field is `purchaseDate`, and it can legitimately predate when a record was entered into this system (the seed itself back-fills historical purchases). Labeling it "Date Added" would misstate what the value means.
3. **"In Use" status instead of "Rented."** CLAUDE.md's Rental Engine defines the state machine as `Available ↔ In Use`, matching the seed's actual status values. "Rented" implies a lease/checkout relationship the schema doesn't model — the field is a device state, not a rental record.
4. **No Edit endpoint or icon.** Explicit non-goal in CLAUDE.md — not required by the brief. Keeping hardware mutation to add/delete/repair-status keeps the state space (and what needs guarding) smaller.
5. **Domain validation moved server-side, to account creation.** CLAUDE.md rules out self-service signup — accounts are admin-provisioned only. The login form's job is just a credential check; the `@booksy.com`-only rule is enforced once, when the admin creates the account, which is the only point an out-of-domain email could actually be entered.
6. **AI search bar wired to `POST /api/search`, not a client-side substring filter.** The brief's AI-native pillar (Semantic Search) requires understanding natural-language intent (e.g. "something to test a mobile app on" → phones), which a substring filter can't do. The search bar is the same UI element; only its backing call changes.
7. **Sortable table headers, not shown in the wireframe.** CLAUDE.md's Management Engine explicitly requires sort/filter on the dashboard list. The static wireframe doesn't render interactive header states — low-fidelity mockups typically don't — but the brief calls for the behavior.
8. **Admin Panel link conditional on role.** `AuthGuard` gates `/admin` to admins; showing the link to a non-admin would let them navigate into a page that immediately blocks them. Hiding the link avoids a dead-end click, and matches CLAUDE.md's "Roles beyond Admin/User" non-goal (nothing in between to design a partial-access state for).
9. **AdminView is tab-based (Hardware / Users), not a single list.** The wireframes only show hardware management; admin-only account creation (`POST`/`GET /api/users`) is a required, already-built brief capability with no corresponding mockup screen, so it's added as a second tab rather than invented as a standalone route.
10. **`Hardware.notes` / `Hardware.history` are internal-only and not surfaced anywhere.** Both fields exist on the model and are populated from the seed, but no wireframe screen shows them and nothing in the brief requires displaying them. A device-detail tooltip exposing them is a plausible stretch goal, not part of the core path for this build.

## API Surface
*(copied verbatim from CLAUDE.md — if these two tables ever disagree, CLAUDE.md is stale, not this file)*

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

