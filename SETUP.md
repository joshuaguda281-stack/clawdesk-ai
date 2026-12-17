# Setup and reproducible verification

## Requirements
- Node.js 24 or later (the app uses built-in node:sqlite).
- npm; no app packages need installation.
- Optional: Docker and Compose for containerized local development.
- OpenClaw is not required to run the app. A tenant-pinned stdio MCP bridge is included; Gateway registration and end-to-end tool invocation remain unverified.

## Local run with isolated demo data
From the project directory:

~~~sh
node --version
npm --version
PORT=3001 DATABASE_PATH=./data/challenge-demo.sqlite npm run dev
~~~

Open http://127.0.0.1:3001. This separate database path prevents judge/demo writes from mixing with the default data/clawdesk.sqlite. Use fictional test data only. Signup requires a unique email and password of at least 12 characters. There are no seeded judge credentials; create a disposable account through the onboarding wizard. Do not reuse a personal password.

Stop the server with Ctrl+C in its terminal. Preserve or remove the isolated demo database only after confirming it contains no needed work.

## Test and configuration checks

~~~sh
npm run check
docker compose -f compose.yaml config --quiet
~~~

Recorded verification at package preparation: npm run check passed 15 tests (Node syntax checks plus node:test HTTP/database tests); Compose configuration validation passed. Tests use in-memory SQLite. Compose validation does not build or start a container.

## Optional Compose run

~~~sh
docker compose up --build
~~~

This writes image layers and a named SQLite volume in Docker engine storage outside the source folder. It was not done for this submission package. Review that side effect before running.

## Public source / ClawHub
No Git remote or public repository URL is present, no package lockfile exists, and no ClawHub skill/plugin is part of this app. Do not fabricate a link. Publish/review a repository or shareable package only after the owner chooses licensing and checks for private data and secrets.

## OpenClaw MCP bridge (implemented; Gateway setup pending)

The repository includes openclaw-mcp.mjs, a stdio MCP server exposing tenant-pinned service lookup, UTC availability, and booking creation. It requires CLAWDESK_BUSINESS_SLUG and reads DATABASE_PATH; it refuses to start without a valid tenant slug. Automated contract tests use a disposable synthetic database.

To connect a local OpenClaw Gateway, first create a dedicated disposable demo database and tenant, then configure an MCP server with command=node, args=[absolute path to openclaw-mcp.mjs], cwd=the project path, and env values DATABASE_PATH=the dedicated demo database and CLAWDESK_BUSINESS_SLUG=that tenant slug. Use the OpenClaw MCP page or documented MCP registry commands; then probe and verify only the three clawdesk_* tools. Gateway configuration has not been performed for this project. Never point the bridge at production data or a tenant you are not authorized to operate.

## Challenge-specific status
The MCP bridge code and protocol/persistence tests are present, but this Gateway has not been configured to load it, no OpenClaw model tool call has been verified, and no challenge demo video exists. A dedicated synthetic database/tenant, successful OpenClaw MCP probe, and recorded agent-executed booking remain prerequisites for a valid Challenge Round 2 entry.
