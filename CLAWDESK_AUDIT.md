# ClawDesk AI 2.0 — Audit

Audit date: 2026-12-17. Scope: actual files under <project-root>; no Git repository was present at audit time. No files outside this project are in scope.

## Current implementation (verified from source)
- Runtime: Node 24 built-ins, native SQLite, custom HTTP server, static HTML/JS/CSS. Package has syntax build and node:test checks; no external npm dependencies.
- Auth: email/password signup/login, scrypt salted hashes, random opaque session cookie stored by SHA-256 digest, 7-day expiry, HttpOnly/SameSite=Strict; Secure when NODE_ENV=production. Same-origin check only rejects a present mismatched Origin. Authenticated mutations require session CSRF token. There are no roles, email verification, MFA, account recovery, platform admin, suspension, or subscription enforcement.
- Tenancy: handler gets tenant ID from session for private routes and resolved slug for public chat. Most reads/writes use tenant predicates. Schema contains composite foreign keys/triggers for selected cross-tenant relationships, but tenant enforcement is not uniformly expressed in all relations; migrations are schema CREATE statements, not versioned migrations.
- Agent: deterministic regex routing, not an LLM; fixed business-record tools for appointments, products/orders, listings/viewings, hours, escalation. No configurable instructions/memory/retrieval, structured agent runtime, trace/usage metrics, approvals, or workflow scheduler. No shell/filesystem tool exposure.
- Integrations/payments: no WhatsApp, Telegram, email, M-Pesa, invoice, quotation, or payment callback routes/adapters. This is honest sandbox behavior, not a stubbed live service.
- Operations/deployment: compose starts a single Node service and named SQLite volume; Dockerfile includes a healthcheck and non-root user. Compose explicitly labels itself development, has no secret config, PostgreSQL, Redis, proxy/TLS, migration runner, backup/restore, monitoring, or production separation. SQLite data files already exist in target and must be preserved.
- UX/workflows: tested wellness booking, retail inventory order, real-estate listing/viewing request, escalation, and two-tenant isolation. No garage job cards, salon template-specific config, scheduled reminders, platform admin, plans, analytics, or notification delivery.
- Verification baseline: latest recorded npm run check had 10 passing tests; Compose config was valid. This audit did not yet rerun those checks.

## Security/data-integrity observations
1. Rate limiter deletes the oldest active key when map reaches 10,000, enabling active-bucket eviction under source-address churn. Fix chosen for this phase: prune expired buckets and reject new keys when full rather than evict active throttles; expose explicit 503 saturation response. Existing buckets continue to function.
2. SQLite is single-node and rate limits are process-local; multi-instance enforcement needs shared storage. Deploying multiple replicas now is unsafe operationally.
3. No platform-admin or payment/webhook code exists. Never expose a mark-paid path or claim callback verification. M-Pesa callback safety must remain unmet until signature/credentials/provider proof and reconciliation design land.
4. SQLite schema changes are applied by schema.sql at startup but there is no migration version table or tested backup/restore procedure.
5. Rate caps are process-local; public chat content is stored unencrypted and contact data is retained without configurable policy. No uploads/doc ingestion exist.
6. Production security has not been independently reviewed. Existing SQL values are parameterized, output uses textContent in the chat and escaped dashboard helpers; CSP and response security headers exist.

## Prioritization principle
Close concrete security/data-integrity issues in the existing slice first. Do not add a fake AI provider, pretend-live payment or channel, unprotected super-admin, or placeholder UI merely to satisfy breadth. Build auditable foundations incrementally and test them before adding commercial features.
