# Demo recording checklist

## Before recording — blockers
- [ ] Create a dedicated synthetic database/tenant and configure the implemented stdio MCP server in OpenClaw; this Gateway is not configured yet, so no compliant challenge demo can be recorded.
- [ ] Probe the MCP bridge and verify OpenClaw exposes only the three narrow tenant-pinned service/availability/booking tools; test unavailable slots. Do not grant agent shell/filesystem/database access.
- [ ] Create a fresh isolated SQLite demo database; use fictional salon, service, staff, and working hours. Never use the default or any private customer database.
- [ ] Confirm the real configured OpenClaw model/tool setup and any provider costs. Never show secrets.
- [ ] Record and review a 2–3 minute video. Every OpenClaw tool call and persisted state change must be real, not an overlay or scripted claim.
- [ ] Decide and review public repository/ClawHub publication and license; no repository URL currently exists.
- [ ] Read DEV official rules/eligibility and confirm owner/team details. Official page states the Round 2 submission period ends December 23, 2026, 11:59 PM PST.

## Screens to record after blockers close
- [ ] Public landing page with sandbox labeling.
- [ ] Eight-step owner setup and fictional salon configuration.
- [ ] Owner review/activation confirmation.
- [ ] Dashboard showing saved service, stylist, and schedule.
- [ ] Actual OpenClaw session receiving a booking request.
- [ ] OpenClaw's real service lookup and availability tool calls.
- [ ] OpenClaw's real booking tool call with validated slot/result.
- [ ] Dashboard refresh showing the same persisted booking.
- [ ] Execution trace/state linkage proving OpenClaw did the work.
- [ ] Closing slate distinguishing local sandbox from live integrations.

## Privacy and recording hygiene
- [ ] Fictional names/contact data only.
- [ ] No passwords, API keys, cookies, tokens, .env files, private paths, or unrelated conversation history visible.
- [ ] No real outbound messages, real payments, or live customer records.
- [ ] Clear sandbox labeling.
- [ ] Manually redact any transcript; make it public only with owner approval.

## Current status
The MCP bridge protocol and persisted booking path pass automated tests, but this Gateway has not loaded it and no OpenClaw model tool call is proven. The homepage, wizard, demo page, and local booking app alone are not sufficient to claim a valid OpenClaw Challenge entry.
