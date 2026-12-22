*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

## What it does

Small service businesses — salons, barbers, independent studios — spend real time answering the same three questions over and over: what services do you offer, who is free, and when can I book? ClawDesk AI is a multi-tenant sandbox where an owner saves their services, staff, and weekly hours. An OpenClaw agent then answers those questions through a narrow, tenant-pinned MCP bridge: it reads the actual saved records, checks real conflict-free availability, and writes a confirmed booking that appears in the owner's dashboard.

The sandbox is fully local and uses only synthetic data. No messages are sent, no payments processed, no customers contacted.

## How it works

**Application stack:** A Node.js 24 HTTP server with built-in SQLite (`node:sqlite`), a static HTML/CSS/vanilla-JS frontend, and no third-party npm dependencies. Each business gets a separate tenant slug and a database-scoped set of records: services, staff, schedules, bookings, products, listings, and conversations.

**OpenClaw integration — `openclaw-mcp.mjs`:** A stdio MCP server (protocol `2025-03-26`, server name `clawdesk-salon`). It exposes exactly three tools to the agent:

| Tool | What it does |
|------|--------------|
| `clawdesk_services` | Lists the active services of the pinned tenant |
| `clawdesk_availability` | Returns conflict-free UTC slots for a service on a given date, drawn from saved business and staff hours |
| `clawdesk_book_appointment` | Re-validates service, staff, working hours, conflicts, and future start time server-side, then writes one confirmed booking and an audit row in `agent_tool_calls` |

**Tenant pinning:** The tenant slug comes from `CLAWDESK_BUSINESS_SLUG` at process start. Tool inputs cannot choose or change the tenant. The server refuses to start without a valid, registered slug — an agent calling the bridge can only operate on the one business the operator authorized.

**How to try it:**

```bash
git clone https://github.com/joshuaguda281-stack/clawdesk-ai.git
cd clawdesk-ai

# Run the 17 automated tests (Node built-in test runner, in-memory SQLite)
npm run check

# Start the web app with an isolated demo database
PORT=3001 DATABASE_PATH=./data/challenge-demo.sqlite npm run dev
# Open http://127.0.0.1:3001 → create a business → add a service, staff member, and schedule → activate

# Start the MCP bridge pointed at the synthetic demo tenant
DATABASE_PATH=./data/challenge-demo.sqlite \
  CLAWDESK_BUSINESS_SLUG=juniper-studio \
  node openclaw-mcp.mjs

```

Full instructions are in `SETUP.md`. Judge reproduction steps are in `JUDGE_TESTING.md`.

To connect the bridge to a local OpenClaw Gateway, register an MCP server entry with `command=node`, `args=[absolute path to openclaw-mcp.mjs]`, and the two env values above. The `toolFilter` should include only the three `clawdesk_*` tools. Then run:

```bash
openclaw mcp probe      # should report: clawdesk-salon: 3 tools

```

## Demo

**Video (download):** https://raw.githubusercontent.com/joshuaguda281-stack/clawdesk-ai/main/demo/clawdesk-openclaw-demo.mp4 — the narrated screencast (3 minutes 37 seconds), straight from the repository.

**Video (embedded player):** paste your hosted URL here after uploading the MP4 to YouTube (Unlisted), Vimeo, or Loom: `[paste YouTube/Vimeo/Loom link]`

The video is a narrated screencast of the real web application, recorded with Playwright against a live local server and a throwaway SQLite database. It shows the agent-facing workflow from start to finish:

1. The public landing page.
2. Owner signup through the complete wizard: account creation, business information, industry selection (Salons / barbers), location, first service (Signature cut, 45 minutes, $30), first staff member (Mina), channel preferences, assistant setup, and review with owner-confirmed activation.
3. The owner dashboard with the saved service, staff, and metrics.
4. An availability check for 2030-06-03 returning the 09:00 UTC slot with Mina.
5. The customer chat at `/?business=<slug>`: the message `book Signature cut 2030-06-03 09:00` and the assistant's real confirmation reply.
6. The dashboard with the persisted confirmed booking for Jamie.
7. Terminal scenes for the OpenClaw side: `openclaw mcp probe`, the agent turn's three tool calls (`clawdesk_services`, `clawdesk_availability`, `clawdesk_book_appointment`), and the SQLite booking and audit rows.

Every browser scene is a genuine interaction with the running server — the booking shown in the dashboard was created live by the chat request during recording. Narration is synthesized offline with ffmpeg's flite filter.

**Transparency note for scenes 7:** those terminal scenes restate the recorded run in `demo/transcript.md`, whose model decisions came from a scripted local stub (`demo/scripted-stub.mjs`, an OpenAI-compatible endpoint on 127.0.0.1), not a live language model. The OpenClaw 2026.12.17 runtime, the MCP stdio transport, the actual tool executions, server-side re-validation, and the SQLite writes in that run were real, and the video says the model was scripted. A live hosted model has not been run.

Transcript excerpt (tool call 3):

```
Arguments:  { "serviceName": "Signature cut",
              "staffId":      "c65e37c1-61db-437e-b097-8e644bd450d3",
              "startsAt":     "2030-06-03T09:00:00.000Z",
              "customerName": "Jamie (synthetic)" }

Result:     { "business": "Juniper Studio",
              "booking":  { "id": "a34ed8f1-ebae-4bc2-997c-91849bd14c21",
                            "status": "confirmed" },
              "verifiedPersisted": true }

```

## Track

**Workshop Wonders.** ClawDesk AI automates a recurring, error-prone operations task: checking real availability and writing a confirmed booking through a narrowly scoped, permission-bounded agent integration. The MCP bridge enforces that the agent stays inside the tenant it was given, works only from verified saved data, and cannot book a slot that was not returned by the availability tool. That scope discipline is what the Workshop Wonders track is about — a targeted productivity workflow, not a general-purpose shell.

## Setup

- **Repository:** https://github.com/joshuaguda281-stack/clawdesk-ai
- **Requirements:** Node.js 24 or later, npm. No package installation needed.
- **Tests:** `npm run check` — 17 tests covering the web app, onboarding flow, and MCP bridge protocol and persistence.
- **Data:** all data is synthetic. No credentials, keys, or personal data are in the repository.
- **License:** Apache-2.0 (see `LICENSE` and `NOTICE`).

## Agent Session

The session transcript is in `demo/transcript.md`. It includes every command, the full tool arguments and results, and the confirming SQLite queries. As noted in the Demo section, model decisions in the recorded run come from a scripted stub, not a live language model.

---

*Disclosure: OpenClaw was used as a development assistant. The ClawDesk application itself makes no language model calls — its customer-chat assistant is deterministic and database-backed. No third-party npm packages are used. The application does not connect to WhatsApp, Telegram, email, payment processors, shipping providers, or any live external service.*

#openclawchallenge

