# Judge testing instructions (safe local sandbox)

## Important limitation
The project has a tenant-pinned MCP bridge and automated protocol/persistence tests, but this Gateway is not configured to load it and no OpenClaw model invocation has been verified. Steps below test ClawDesk only, not the challenge's end-to-end OpenClaw requirement. A judge demo must use a dedicated synthetic tenant, connect/probe the MCP server in OpenClaw, and show the agent actually invoking tools.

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

## Still required for judge testing
Configure the implemented MCP server in OpenClaw against a dedicated synthetic database and tenant; run the MCP probe; verify that the OpenClaw model can call only the tenant-pinned salon tools; then supply a reproducible session workflow and record a short video showing real calls and the persisted booking/audit reference. Do not claim the current UI-only flow or MCP contract test meets the challenge requirement. No public repo or shareable skill currently exists.
