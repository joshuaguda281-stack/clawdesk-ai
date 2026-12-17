# Security notes

## Current safeguards
- Per-business tenant ID comes from the authenticated server-side session; dashboard database queries filter by that ID. Public chat resolves its business by public slug and keeps conversation/tool queries within that business.
- Passwords use Node scrypt with a per-account random salt. Opaque session tokens are random, only SHA-256 token hashes are stored, cookies are HttpOnly and SameSite=Strict, sessions expire after seven days, and logout revokes the session. Production mode adds Secure cookies (requires HTTPS).
- Mutating authenticated API requests require a per-session CSRF header; same-host Origin checks reject cross-site browser requests. API body size is capped at 16 KiB; authentication and public chat are rate limited per process/IP.
- SQLite foreign keys, parameterized SQL, per-tenant predicates, booking transactions/overlap checks, output encoding in the UI, CSP, nosniff, frame denial, and no third-party client scripts.
- Assistant behavior is deterministic sandbox logic with a fixed tool allowlist and DB-backed business facts/availability/bookings/escalations. It does not call an LLM or external channel.

## Important limitations and deployment requirements
- This project is a development vertical slice, not independently audited or certified. Do not use it to store sensitive health, payment-card, government-ID, or other regulated data.
- The public business slug is discoverable/shareable access to the customer chat; it is not an authentication boundary. Do not expose private customer conversations through public APIs. Current APIs return no public conversation history.
- Rate limits are in-memory and process-local. Add a shared limiter, proxy-aware client identity, abuse monitoring, and stricter public endpoint protections before internet exposure.
- SQLite is single-node oriented. Back up the data volume, protect it at rest, restrict file and network access, and plan PostgreSQL plus migration/concurrency review before horizontal scaling.
- The app trusts the Host header when validating Origin. Deploy behind a trusted TLS reverse proxy, configure an explicit host allowlist before public exposure, and do not enable arbitrary proxy-header trust.
- Email verification, account recovery, lockout policy, MFA, staff roles, audit logging, retention/deletion controls, privacy notices/consent, production monitoring, and formal threat-model review are not implemented.
- Default schedules and all timestamps use UTC. Local timezone/DST/holiday correctness is deferred; confirm business-local times before any real booking usage.
- Sandbox chat and sample/demo paths must not be represented as live WhatsApp, live AI, payment processing, order fulfillment, carrier status, or delivered notifications.

## Before production
1. Obtain a security review and threat model; add full integration/abuse tests and dependency/image scanning.
2. Configure HTTPS and Secure cookies, host allowlist, reverse proxy limits, centralized secrets management, backups and restore drills.
3. Move persistence to managed PostgreSQL with tenant-safe migrations, connection pooling, concurrency tests, row-level defense-in-depth if appropriate.
4. Implement privacy/retention policy, user disclosure/consent, human escalation operations, support runbooks, observability and incident response.
5. Review vendor terms and credentials before connecting any LLM, WhatsApp Business API, payment provider, email, or carrier.


## Additional MVP slice safeguards
- Retail product/order APIs derive business scope only from the session; assistant lookup and order creation derive it from the resolved public business slug. Order items have composite business/order and business/product foreign keys.
- Retail checkout is a SQLite immediate transaction: product existence and quantity are checked in the owning tenant, order/item rows are written, and stock is decremented atomically. The response explicitly says no payment, shipment, or fulfillment occurred.
- Listing lookups and viewing-request writes are tenant-scoped; viewing requests use composite tenant/listing and tenant/conversation foreign keys. Requests are not confirmed appointments.
- Database triggers guard tenant mismatches for service/staff assignments, bookings, conversation messages, and escalations. A bounded in-memory rate-map prevents unbounded key growth.
- Calendar dates now reject normalized invalid days (for example, February 30). Schedule math remains UTC and does not handle DST/local time.


## ClawDesk 2.0 audit follow-up
- SQLite BEFORE INSERT/UPDATE guards verify tenant IDs for staff/service assignment, bookings, messages, and escalations; staff-hours now also checks the owning staff tenant. Relational tests exercise attempted cross-tenant updates.
- Rate limiter is process-local and bounded: expired buckets are pruned, active buckets are not evicted, and saturated new keys fail closed (503). This does not provide shared enforcement across instances; do not horizontally scale the current SQLite app.
- There is currently no invoice/payment model or M-Pesa callback route. No callback can set a paid state because neither exists. Do not treat this absence as a verified Daraja integration or payment workflow.


## Owner onboarding
- Onboarding drafts are keyed by authenticated business ID. GET/PUT/activate endpoints are behind existing origin, session and CSRF gates; no public slug can read or change a draft.
- Draft JSON is bounded by the existing request body limit and validated server-side. Activation requires complete valid details, at least one service/product, an explicit confirmation, and runs tenant record creation in a transaction. Completed setup cannot be edited through the draft endpoint; repeated activation is idempotent.
- Setup stores channel choices and assistant preferences but does not enable provider credentials, claim delivery, or execute custom instructions. Never treat those preferences as live integration configuration.


## Static demo and local setup helper
- /demo.html is a separate static document with synthetic content, no scripts/forms/API calls, and no application data access. It is read-only; it is not an interactive tenant or clone of production records.
- The optional setup helper runs deterministic keyword rules in the browser on text the owner enters. It makes no network/LLM call and does not set prices, schedules, stock, or provider credentials. Suggested description/instructions remain draft data and require owner application, review, and final activation confirmation. The live assistant does not execute these custom instructions.
