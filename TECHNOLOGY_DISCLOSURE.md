# Technology disclosure

## Actual application stack
- Node.js v24.22.2; npm 12.2.2.
- Node built-ins: HTTP, crypto, filesystem, and node:sqlite.
- SQLite relational database; schema in schema.sql.
- Static HTML/CSS and vanilla JavaScript; no React, TypeScript, Vite, or frontend component library.
- Automated tests use Node's built-in node:test and fetch.
- npm ls --depth=0 reports no installed third-party npm dependencies. No npm lockfile is present.
- Docker Compose and Dockerfile exist; no image build/container deployment was performed for this package.

## OpenClaw and model provider
The local OpenClaw agent listing reported main configured with openai/gpt-6-luna at preparation time. This is the OpenClaw development-agent configuration, not a provider used by the ClawDesk application. ClawDesk customer chat is deterministic and database-backed; there is no model API call or model-provider adapter in its request path. OpenAI hosted-model use through the local OpenClaw gateway may incur account usage charges; exact account billing/plan was not inspected. No credentials are included here.

## Other integrations and paid services
No live WhatsApp, Telegram, email, M-Pesa, payment processor, Requesty, shipping provider, MLS feed, or LLM integration is connected. No API credentials are needed to run the local sandbox. No paid external service is required by the current application itself. The configured hosted OpenAI model may have separate usage costs if used for agent/development work.

## Pre-existing components and provenance
The ClawDesk Node/SQLite application, onboarding, static demo, and business workflows existed in this local project before this submission package was prepared and were iteratively modified in this workspace. OpenClaw was used as a development assistant. No third-party app dependency is declared in package.json. The project is a Git clone with origin `https://github.com/joshuaguda281-stack/clawdesk-ai`. No LICENSE file exists; licensing and public release eligibility require owner review before the repository is linked in the submission.

## Testing tools
The host has Google Chrome and OpenClaw browser QA tooling; they were used for local visual testing and are not required at application runtime. No external image/font CDN or live marketing analytics was added.
