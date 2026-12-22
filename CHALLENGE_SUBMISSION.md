*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

# ClawDesk AI — tenant-scoped booking assistant with an OpenClaw MCP bridge

## What it does
Small service businesses (salons, barbers, and similar) lose time answering the same questions: which services are offered, who is free, and when. ClawDesk AI is a multi-tenant sandbox where an owner saves services, staff, and weekly hours. An OpenClaw agent then reads those records through a narrow, tenant-pinned MCP bridge, checks real saved availability, and creates a confirmed booking that appears in the owner's dashboard.

Everything runs locally with synthetic data. The sandbox sends no messages, takes no payments, and contacts no customers.

## How it works
- **Application:** a Node.js 24 HTTP server with built-in SQLite (`node:sqlite`) and a static HTML/CSS/JavaScript frontend. It has no third-party npm dependencies.
- **OpenClaw integration:** `openclaw-mcp.mjs` is a stdio MCP server (protocol `2025-03-26`, server name `clawdesk-salon`). It exposes three tools:
  - `clawdesk_services`: lists the active services of the pinned tenant.
  - `clawdesk_availability`: returns saved, conflict-free slots for a service on a UTC date.
  - `clawdesk_book_appointment`: revalidates service, staff, working hours, conflicts, and future start time, then persists one confirmed booking and an audit row in `agent_tool_calls`.
- **Tenant pinning:** the tenant slug comes from `CLAWDESK_BUSINESS_SLUG` at process start. Tool inputs cannot choose a tenant, and the server refuses to start without a valid one.
- **Gateway:** `clawdesk-salon` is registered in OpenClaw (`openclaw mcp list`) and was probed in an isolated OpenClaw Gateway test profile (`demo/transcript.md`), exposing only the three tools above.
- **Website chat:** the customer chat on each business page is deterministic and database-backed. It is a separate feature and not an OpenClaw agent.

Try it locally:
```bash
git clone https://github.com/joshuaguda281-stack/clawdesk-ai.git
cd clawdesk-ai
npm run check                                   # 17 automated tests
PORT=3001 DATABASE_PATH=./data/challenge-demo.sqlite npm run dev   # web app at http://127.0.0.1:3001
DATABASE_PATH=./data/challenge-demo.sqlite CLAWDESK_BUSINESS_SLUG=juniper-studio node openclaw-mcp.mjs   # MCP bridge (stdio)
```
Full instructions are in `SETUP.md`. Judge steps are in `JUDGE_TESTING.md`.

## Demo
**Video:** `demo/clawdesk-openclaw-demo.mp4` (217 seconds, narrated screencast of the real web UI, recorded with Playwright against a live local server and a throwaway SQLite database). Direct download: https://raw.githubusercontent.com/joshuaguda281-stack/clawdesk-ai/main/demo/clawdesk-openclaw-demo.mp4

What the video shows:

1. The public landing page.
2. Owner signup through the full wizard: account, business info, industry (Salons / barbers), location, service (Signature cut, 45 min, $30), staff (Mina), channels, assistant, review, and owner-confirmed activation.
3. The owner dashboard with the saved service, staff, and metrics.
4. An availability check for 2030-06-03 returning the 09:00 UTC slot with Mina.
5. The customer chat at `/?business=<slug>`: the message `book Signature cut 2030-06-03 09:00` and the assistant's real confirmation reply. The booking shown next in the dashboard was created live by this request during recording.
6. The dashboard showing the persisted confirmed booking for Jamie.
7. Terminal scenes for the OpenClaw side: `openclaw mcp probe`, the agent turn's three tool calls, and the SQLite booking and audit rows.

**Important:** the browser scenes are genuine interactions with the running server. The agent-turn terminal scenes restate the recorded run in `demo/transcript.md`; the model's decisions in that run came from a scripted local stub, not a live language model. OpenClaw's runtime, the MCP transport, the tool execution, and the database writes are real. A run with a live hosted model has not been performed. The video says this on screen.

Full evidence is in `demo/transcript.md`. The reproduction steps are in `demo/README.md`.

## Track
**Workshop Wonders.** The project automates a recurring operations task: checking availability and booking appointments. It draws on the track's emphasis on workflows and productivity. The MCP bridge keeps the agent inside tenant-authorized, validated business operations.

## Setup
- **Repository:** https://github.com/joshuaguda281-stack/clawdesk-ai
- **Requirements:** Node.js 24 or later and npm. No package installation is needed. Docker Compose is optional.
- **Reproduce:** follow the commands above, or read `SETUP.md`.
- **Verification:** `npm run check` runs 17 tests covering the web app, onboarding, and the MCP bridge. The MCP tests run the real stdio server against a disposable database.
- **Data:** the synthetic demo database is created locally in `data/` and is not committed.

## Agent Session
The session transcript is in `demo/transcript.md`. It contains the commands, tool arguments, results, and database evidence. The model was a scripted stub, as described in the Demo section. No live model session has been performed.

## Disclosure
- **License:** Apache-2.0 (see `LICENSE` and `NOTICE`).
- **Model provider:** the OpenClaw development assistant was configured with `openai/gpt-6-luna`. It was used for development only. The ClawDesk application does not call any language model.
- **Third-party code:** none. The application has no third-party npm dependencies. It uses Node.js built-ins only.
- **Pre-existing work:** the ClawDesk codebase existed before this challenge entry and was extended for it. The OpenClaw MCP bridge (`openclaw-mcp.mjs`) and its tests were added for this entry. The demo scripts in `demo/` were written for this entry; the stub is not a language model.
- **Paid services:** none required to run the project.
- **Not connected:** WhatsApp, Telegram, email, SMS, payment processors, shipping, MLS feeds, and live LLM calls.
- **Data:** all data is synthetic. No credentials, keys, or personal data are included.

See `TECHNOLOGY_DISCLOSURE.md` for details.

#openclawchallenge
