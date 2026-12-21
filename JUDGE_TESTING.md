# Judge testing instructions (safe local sandbox)

## Scope
The app's customer chat is deterministic. The OpenClaw integration is the tenant-pinned MCP bridge (`openclaw-mcp.mjs`) with three tools. Steps 1–8 test the web app. The MCP bridge is tested by `npm run check`.

## Isolated setup
1. Follow SETUP.md and launch with PORT=3001 DATABASE_PATH=./data/challenge-demo.sqlite npm run dev. This uses a separate synthetic database file, not the default local data file.
2. Open http://127.0.0.1:3001 and create a disposable business. Use fictional business/customer data and a unique test email. There are no default demo credentials; do not use credentials from another system.
3. Choose Salons / barbers. Add service Signature cut (45 min), a fictional staff member, and weekday hours including 09:00 UTC. Review and activate.
4. In the dashboard, confirm the service and staff were saved. Use Copy customer chat link to open the tenant's sandbox chat.
5. Send: book Signature cut 2030-06-03 09:00. The app parses this explicit service/date/time format and checks saved hours/availability. Use a fresh account/database for an unbooked slot.
6. Verify the sandbox assistant replies with a booking reference and the same booking appears in that business's dashboard. The source is the app's deterministic sandbox assistant, not OpenClaw.
7. Optionally send I want to talk to a human; confirm the escalation appears in the owner dashboard. No staff notification is sent.
8. For non-interactive product browsing without account access or writes, open /demo.html; it contains fictional static content and no API calls.

## Checks
Run npm run check; expected result is 17 passing tests (app, onboarding, and MCP bridge). Run docker compose -f compose.yaml config --quiet for syntax validation only.

## No secrets or real data
No test passwords are published. Create your own disposable account locally. Never use real customer information, payment details, outbound customer notifications, or production database files. Do not provide judges gateway credentials or environment files.

## Optional OpenClaw check
The tenant-pinned MCP bridge can be probed as described in SETUP.md. Judges should run it against the synthetic `juniper-studio` tenant only.
