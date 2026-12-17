# ClawDesk AI implementation plan

## Goal
Deliver a secure, runnable, testable first vertical slice in /home/icy/clawdesk-ai for small service businesses to onboard, publish services and staff availability, book appointments, and handle conversations with deterministic database-backed tools and human escalation.

## Included
- Tenant/business signup and login; password hashing; opaque server-side sessions; logout; tenant data isolation on every private query.
- Business profile, operating hours, services/prices/durations, staff and staff-service assignment.
- Availability derived from business/staff hours and existing bookings.
- Booking creation/cancellation with overlap validation and transactions.
- Public sandbox conversation tied to a business slug; verified SQLite information tools; booking tool; persisted human handoff.
- Authenticated dashboard for business setup, services/staff/availability, bookings, and escalation inbox.
- Responsive accessible UI, local demo seed, tests, Dockerfile/Compose, local development docs, .env.example, SECURITY.md.

## Deferred
- Live WhatsApp account linking/Meta Business API; live LLM calls, streaming and prompt management.
- Payments, inventory/order fulfilment, live carrier tracking, outbound SMS/email.
- Multi-location, recurring/holiday calendars, calendar sync/timezone administration.
- PostgreSQL/multi-replica operation, SSO/enterprise RBAC, audit export, compliance certification.

## Architecture
- Node.js 24 HTTP service; SQLite persistence via node:sqlite; schema initialized at startup.
- Passwords hashed with scrypt. Session uses random opaque token; only SHA-256 hash stored; HttpOnly/SameSite cookie, Secure in production, expiry/revocation.
- Authenticated businessId comes only from the server-side session. Every private query filters by businessId. Public routes resolve tenant by public slug.
- Mutations: JSON API, origin/CSRF checks, validation, bounded request bodies, security headers, rate limits on auth/public chat.
- Assistant uses a deterministic sandbox adapter with an allowlist of typed DB-backed tools. No LLM or WhatsApp credentials assumed.
- Static HTML/CSS/JS, API-backed dashboard, no third-party scripts/CDNs.

## Execution and acceptance
1. Create status/plan, implement schema and API.
2. Add deterministic assistant and dashboard.
3. Add tests, Docker and docs.
4. Run tests and server/build smoke checks; verify tenant boundaries and booking overlap rejection.
5. Record evidence and remaining phases in BUILD_STATUS.md.

## Security invariants
- Tenant ownership never comes from request-provided business IDs on authenticated operations.
- Session lookup and business record access are tenant-scoped.
- Public access is scoped to business slug and rate limited; do not disclose secrets.
- Assistant may invoke only registered DB-backed tools and must not invent availability, booking state or business facts.
- Demo output is labeled sandbox; production secrets are supplied by deployer only.
