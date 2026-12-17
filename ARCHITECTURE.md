# Architecture and actual OpenClaw relationship

## Current runtime

- Browser UI: static HTML, CSS, and vanilla JavaScript in public/, served by the Node server. There is no React app, TypeScript bundle, or Vite build.
- Backend: server.mjs, a built-in Node.js HTTP server. It implements signup/login, sessions and CSRF checks, tenant-scoped routes, service/staff/hour management, bookings, products/orders, listings/viewing requests, onboarding, and chat.
- Database: SQLite via Node's built-in node:sqlite; schema and constraints are in schema.sql. It is a single-node local sandbox, not PostgreSQL.
- Business assistant: fixed intent matching calls app-internal functions for service lookup, availability, booking, inventory/order, listings/viewing inquiry, and escalation. These operations use the business ID resolved from the session or slug and persist sandbox state. It is deterministic and makes no LLM request.
- Deployment: Docker Compose/Dockerfile exist for the Node/SQLite service, but no production deployment or image build was verified.

## OpenClaw (important distinction)
At preparation time, the local OpenClaw agent configuration reports agent main using openai/gpt-6-luna. OpenClaw was used as a development assistant through its CLI. The project now includes openclaw-mcp.mjs, a minimal MCP stdio server exposing three narrow tools: service lookup, availability lookup, and booking creation. It pins one business slug at process startup, never accepts tenant selection from tool input, checks saved availability and booking conflicts, records the booking reference in a tenant-scoped agent_tool_calls audit table, and sends no messages or payments. MCP process/contract tests exercise the protocol and persisted state.

The local OpenClaw Gateway has NOT been configured to load this MCP server, and no call from the OpenClaw model/runtime has been observed. Therefore the bridge implementation is test-verified but not yet an end-to-end OpenClaw integration/demo. The configured OpenAI model is not used by ClawDesk customer chat. A dedicated synthetic demo database/tenant and an actual OpenClaw MCP probe/session are still required before claiming the challenge workflow.

## Requested stack versus actual stack
FastAPI, PostgreSQL, and React were earlier preferred technologies, but inspection shows they are not present. Do not describe this project as a FastAPI/PostgreSQL/React architecture. The actual stack is Node 24, built-in SQLite, and a static vanilla frontend.

## Integration required before the challenge demo
Implement a documented, permission-bounded bridge from OpenClaw to business operations. At minimum, register/expose narrow tenant-scoped tools for salon service lookup, actual availability lookup, and booking creation; resolve and authorize the tenant server-side; validate inputs; preserve idempotency/auditability; require verified slot data; and return booking IDs. Then demonstrate real OpenClaw tool calls and the persisted dashboard result in a fresh synthetic tenant. Do not grant unrestricted shell, filesystem, or database access to the agent. This target design is not implemented.
