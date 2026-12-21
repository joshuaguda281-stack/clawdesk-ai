*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

> DRAFT — NOT READY TO PUBLISH (pending OpenAI billing resolution). A tenant-pinned MCP bridge for service lookup, availability, and booking is implemented and protocol-tested (17/17 tests pass, Compose config validated). The local OpenClaw Gateway was registered (`clawdesk-salon` MCP server with `clawdesk_services`, `clawdesk_availability`, `clawdesk_book_appointment` tools), but the agent-session demo failed because the `openai/gpt-6-luna` model's credit balance is exhausted. Do not submit until: (1) OpenAI billing/account is resolved, (2) a fresh agent session records real tool calls and persisted booking, and (3) a 2–3 minute video proves the workflow. A dedicated synthetic demo tenant (`juniper-studio`) and database (`./data/challenge-demo.sqlite`) are already configured.

## What it does
ClawDesk AI is a local multi-tenant sandbox for small service businesses. Its tested workflows let an owner configure a salon-style service, staff, and hours; let a customer ask the deterministic website assistant about saved records; check availability; and create a booking visible in the business dashboard. The sandbox also supports inventory-backed retail order requests, property viewing requests, and human escalation records. These are database operations, not live messaging or payment transactions.

## How it works
The current application is a Node.js HTTP server with SQLite and a static HTML/CSS/JavaScript frontend. The website assistant uses fixed intent rules and tenant-scoped database functions to read services, calculate available slots, create bookings, and persist escalations. It does not call a language model.

The project includes openclaw-mcp.mjs, a stdio MCP server with tenant-pinned service, availability, and booking tools. It verifies saved availability and persists bookings with an audit reference; protocol and database tests pass. However, the OpenClaw Gateway is not configured to load it and no OpenClaw model tool call has been observed. The website assistant remains deterministic and is not OpenClaw. A dedicated synthetic tenant, OpenClaw MCP probe, and actual agent-session demo remain blockers.

## Demo
No compliant OpenClaw demo video has been recorded. The app has a real local sandbox booking flow, and /demo.html is a static fictional read-only product tour; neither demonstrates OpenClaw executing a booking. DEMO_SCRIPT.md is a recording plan with the missing integration explicitly marked. Do not describe the current website assistant as an OpenClaw agent.

## Track
Workshop Wonders. The intended problem—reducing repetitive booking and operations work for small businesses—fits the track's operations/workflow emphasis. The current implementation still needs actual OpenClaw tool-driven execution before it can substantiate this fit.

## Setup
The project is currently a local checkout, not a published repository or ClawHub package. No public repository URL exists in the project metadata; none is invented here. SETUP.md contains reproducible local installation and test instructions. A public repository or shareable OpenClaw skill, plus judge-verifiable OpenClaw integration, must be completed before publishing.

## Agent Session
No public agent-session transcript has been created. Do not upload project logs without reviewing them for private data, credentials, and internal paths.

Disclosure: the local OpenClaw main agent was configured as openai/gpt-6-luna at preparation time and used for development assistance. That model is not called by the running ClawDesk application. The application has no third-party npm dependencies; it uses Node built-ins and SQLite. See TECHNOLOGY_DISCLOSURE.md for details.

#openclawchallenge
