# ClawDesk AI 2.0 — Ordered Backlog

Status: ordered from current source audit, 2026-12-17. Items are not claims of implementation.

## P0 — Security/data integrity before feature expansion
1. [DONE] Preserve active throttling buckets during capacity pressure; regression test covers address churn, 429 preservation and expired-key recovery. HTTP returns 503 when the bounded map is saturated.
2. Add schema versioning/migrations and cross-tenant tests for every relationship and mutation; preserve current SQLite data.
3. Add production startup validation, trusted-proxy policy, request timeouts/body byte limits, secret handling, security event/audit log, and backup/restore evidence.
4. Define a least-privilege role/admin model before any super-admin endpoints; no public self-promotion.
5. Define webhook signature verification, idempotency and reconciliation before any M-Pesa paid state. Until then no payment state can be set by callbacks.

## P1 — Useful commercial foundations
6. Extend onboarding schema/UI for country/county/town, configurable industry templates/custom industry, locale/currency/timezone; add migrations and legacy-data defaults.
7. Garage workflow: tenant vehicles, inspection requests, job cards/status and tests; do not represent as completed until end-to-end.
8. Event/workflow engine: persisted jobs, scheduled due times, idempotency, bounded retries/dead letters, cancellation/approval and execution history; scheduled reminders must not imply delivery if no channel is configured.
9. Customer consent/inbox assignment and safe channel adapter interface; implement website queue first, then official provider adapters only with credentials and callback verification.
10. Shared grounded assistant tools/instructions per tenant with policy isolation, tool traces, usage budgets and safe escalation. Keep deterministic fallback when no LLM configured.

## P2 — Billing, analytics and SaaS operations
11. Quote/invoice/tax/payment records with explicit unpaid/verified states; M-Pesa Daraja sandbox design and signed callback validation; duplicate callback/reconciliation/refund approval tests.
12. Plans/trials/quotas and billing-provider abstraction; admin pricing/quotas configurable only after protected admin identity exists.
13. Protected super-admin console with audit, tenant suspension, plans/usage, health, templates and support-access consent. Test privilege boundaries.
14. Real-record business analytics that separates verified received payments, expected quote value and unpaid invoices; platform metrics with tenant-safe aggregates.

## P3 — Production scale and operations
15. Versioned PostgreSQL migration path and integration tests; add Redis only if shared queues/rate limits require it.
16. Production/staging Compose profiles or deployment manifests, reverse proxy/TLS, secret injection, structured redacted logs, monitoring, backup/restore drills and incident response.
17. Accessibility/manual UX QA, responsive dashboard, inbox/calendar/search/filtering and customer-notification delivery tracking.

Each phase updates BUILD_STATUS.md with exact files, tests, incomplete items, and external prerequisites. No fake credentials/integrations or production-readiness claims.
