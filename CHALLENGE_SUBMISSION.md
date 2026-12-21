*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

> **STATUS: NOT READY TO PUBLISH.** Do not publish until all three gates below are closed:
> 1. OpenAI billing for `openai/gpt-6-luna` is restored (credit balance is currently exhausted).
> 2. A fresh OpenClaw agent session makes real `clawdesk_services`, `clawdesk_availability`, and `clawdesk_book_appointment` tool calls, and the booking persists in `data/challenge-demo.sqlite`.
> 3. A 2–3 minute video of that session is recorded and reviewed for privacy.
>
> Verified so far: 17/17 automated tests pass (`npm run check`), the tenant-pinned MCP bridge answers a live JSON-RPC probe against the synthetic `juniper-studio` tenant, and a probe booking persists with an audit row. The probe booking was deleted afterwards so the demo tenant starts clean.

## Project
**ClawDesk AI** is a local, multi-tenant sandbox for small service businesses. An owner configures a salon's services, staff, and weekly hours. An OpenClaw agent then looks up services, checks real saved availability, and creates a confirmed booking through a narrow MCP bridge. The booking appears in the business dashboard.

This is a sandbox. It writes to a local SQLite database. It does not send messages, take payments, or contact customers.

## Track
Workshop Wonders. The problem is repetitive booking and operations work for small businesses.

## How OpenClaw is used
- **MCP server:** `openclaw-mcp.mjs`, a stdio MCP server (protocol `2025-03-26`, server name `clawdesk-salon`).
- **Tenant pinning:** the tenant comes from `CLAWDESK_BUSINESS_SLUG` at startup. Tool inputs cannot select a tenant. The server refuses to start without a valid tenant.
- **Three tools:**
  - `clawdesk_services`: lists active services for the pinned tenant.
  - `clawdesk_availability`: returns saved slots for a service and UTC date.
  - `clawdesk_book_appointment`: revalidates the slot (service, staff, hours, conflicts, future time) and persists one confirmed booking. Each booking is recorded in `agent_tool_calls`.
- **Gateway registration:** the server is registered in the OpenClaw Gateway as `clawdesk-salon`. Registration is documented in `DEMO_CHECKLIST.md`. The registration could not be re-checked in this workspace because the `openclaw` CLI is not installed here.

The website assistant in the app is deterministic and is **not** an OpenClaw agent. The submission must not describe it as one.

## Setup and verification
```bash
npm install            # no third-party dependencies; nothing to install
npm run check          # 17 tests: app, onboarding, and MCP bridge
docker compose -f compose.yaml config --quiet
```
Demo database (synthetic, gitignored):
```bash
DATABASE_PATH=./data/challenge-demo.sqlite CLAWDESK_BUSINESS_SLUG=juniper-studio node openclaw-mcp.mjs
```
Tenant `juniper-studio` contains service `Signature cut` (45 min, sample price), staff `Mina`, and Monday–Saturday 09:00–17:00 UTC hours.

See `SETUP.md` for the full local install, and `JUDGE_TESTING.md` for the judge steps.

## Demo (pending)
- **Video:** `[PENDING — 2–3 min OpenClaw session recording; not yet produced]`
- **Flow to show:** agent receives the request → `clawdesk_services` → `clawdesk_availability` → `clawdesk_book_appointment` → dashboard refresh shows the same booking.
- **Script:** `DEMO_SCRIPT.md`.

`/demo.html` is a static, fictional, read-only product tour. It is not evidence of an agent run.

## Agent session transcript (pending)
- `[PENDING — redacted transcript from the funded, successful session]`
- Review before sharing: remove credentials, local paths, and unrelated conversation.

## Code repository
- `https://github.com/joshuaguda281-stack/clawdesk-ai` (origin remote). Confirm visibility and license before linking it in the submission. No LICENSE file exists yet.

## Disclosure
The OpenClaw development agent was configured with `openai/gpt-6-luna` and used for development assistance. The ClawDesk application does not call any model. Its runtime has no third-party npm dependencies. See `TECHNOLOGY_DISCLOSURE.md`.

#openclawchallenge
