# ClawDesk AI

A dependency-free Node 24/SQLite sandbox for tenant-scoped service booking, retail inventory orders, and real-estate listing/viewing requests. It is not a live WhatsApp, LLM, payment, shipping, or appointment-notification integration.

## Quick start

Requirements: Node.js 24+ (built-in node:sqlite) and npm. In this directory, copy .env.example to .env, then run npm run dev. Open http://127.0.0.1:3000 and create a business with a unique password of at least 12 characters.

Three end-to-end sandbox workflows:

1. Services / wellness: add a service and staff member, set business and staff schedules, share the customer chat link, ask about a service, then request a booking at an available UTC time. The assistant checks the saved schedule and creates a booking only after that check.
2. Retail: add a product with SKU, price, and stock count. In the customer chat, send “order 2 Ember Mug”. The assistant verifies tenant inventory, saves the order and item, and decrements stock in one transaction. This is not paid, shipped, or fulfilled.
3. Real estate: add an active listing with description, city, and asking price. In the customer chat, ask for a showing for its listing title and optionally give a preferred date. The assistant stores a viewing request for the owner; it is not a confirmed appointment.

Each business has a separate slug and database scope. The sample test suite creates actual separate tenant records for each workflow and verifies tenant isolation.

## Verification

Run npm run build, npm test, or npm run check. The tests use Node's built-in test runner and an in-memory SQLite database; they exercise the real HTTP server.

Compose validation without building an image: docker compose -f compose.yaml config --quiet. Starting/building a Docker image writes image layers and volume data to Docker engine storage outside this project. Do that only if the operator separately accepts that side effect.

## Data and behavior

- Signup creates weekday business hours (09:00–17:00 UTC). Staff default to weekdays 09:00–17:00 UTC. Both schedule types can be edited in the dashboard.
- Services, products, listings, orders, bookings, conversations, and requests are tenant-scoped. Product order acceptance atomically decrements stock; stock conflicts fail without creating an order.
- Viewing requests and human escalations appear in their separate dashboard queues. No outbound email/SMS/call is sent.
- Customer chat URL contains a public business slug. Do not put sensitive information in chat. Conversations and contact details are stored in local SQLite.
- Timestamps/schedules use UTC only; there is no local timezone, DST, holiday, or calendar-sync support. Do not use for real-world scheduling until implemented.
- Retail orders are sandbox requests only: no payment, tax, shipping, cancellation/refund, or fulfillment support. Real-estate data is manually entered; no MLS or external listing feed.

## API overview

Public: GET /api/health; GET /api/public/:slug/services; GET /api/public/:slug/availability?serviceId=...&date=YYYY-MM-DD; POST /api/public/:slug/chat.

Auth: POST /api/signup; POST /api/login; GET /api/me; POST /api/logout.

Authenticated endpoints include /api/services, /api/staff, /api/hours, /api/availability, /api/bookings, /api/escalations, /api/products, /api/orders, /api/listings, and /api/viewing-inquiries. Mutations require same-origin checks and the session CSRF token in X-CSRF-Token.

See SECURITY.md for safeguards and production blockers; BUILD_STATUS.md for the exact verification and remaining phases.


## Public homepage and owner onboarding

The public landing page describes tested workflows, industries, product limitations, and honestly states that paid plans are not configured. Get Started begins with a separate owner-account prerequisite, followed by eight visible setup steps: business information, industry selection, location/contact, service/product, staff/hours, channel preferences, assistant setup, and review/owner activation. Progress is stored on the signed-in tenant and resumes on the next login. Activation writes the saved first catalog/team/hours entries to existing tenant tables; legacy POST /api/signup and /api/login remain available.

Industry choices: salons/barbers, garages, real estate, restaurants, hotels, retail, healthcare administration, education, logistics, agriculture, professional services, general SME, and custom business. Categories are persisted as tenant setup context; only existing service booking, retail inventory, and property listing workflows have specialty records. Location fields default country to Kenya; county/town are required. Prices retain the current sandbox USD display; local-currency conversion is not implemented. Channel choices are preferences only: website chat is the existing local sandbox; WhatsApp, Telegram, and email are not connected. Assistant name/instructions are saved as setup preferences but the current deterministic assistant does not consume custom instructions or call an LLM.

Authenticated onboarding routes: GET /api/onboarding reads this tenant's draft and activation state; PUT /api/onboarding validates and saves a partial draft; POST /api/onboarding/activate requires the authenticated owner session, CSRF token, complete setup data, and explicit confirm:true. Draft routes retain existing origin and session-CSRF checks. No separate conversational setup assistant is included; a bounded form wizard was preferred over an ungrounded assistant.


## Read-only demo

Open /demo.html or use the homepage link. It is a separate static page with fictional, source-embedded examples, no script, no sign-in, no form, and no API request. The demo does not read live tenant/customer records or expose an interactive mutating control. It is not a sandbox tenant and contains no database-backed demo data.

## Conversational setup helper

Assistant setup includes an optional deterministic text helper. It reads only text entered into that page, offers conservative suggested business-description/instruction text and a keyword-based category hint, and changes the draft only after the owner chooses Apply. It never infers prices, hours, stock, or provider credentials; the current agent does not execute these saved custom instructions. The owner reviews the saved draft and separately confirms activation.

## OpenClaw MCP bridge

`openclaw-mcp.mjs` is a stdio MCP server (protocol `2025-03-26`, server name `clawdesk-salon`) pinned to a single tenant at startup via `CLAWDESK_BUSINESS_SLUG`. It exposes `clawdesk_services`, `clawdesk_availability`, and `clawdesk_book_appointment`, revalidating availability and writing bookings plus `agent_tool_calls` audit rows in SQLite. See `SETUP.md` and `CHALLENGE_SUBMISSION.md` for details.

## License

Apache-2.0 (see `LICENSE` and `NOTICE`).
