# Demo recording checklist

## Before recording — blockers
- [x] Create a dedicated synthetic database/tenant: `data/challenge-demo.sqlite` with tenant `juniper-studio`, service `Signature cut`, stylist `Mina`, Mon–Sat 09:00–17:00 (recreated 2026-12-21; gitignored).
- [x] Register MCP server in OpenClaw Gateway (re-verify on the recording machine): `openclaw mcp add clawdesk-salon --command node --arg <project-root>/openclaw-mcp.mjs --cwd <project-root> --env DATABASE_PATH=<project-root>/data/challenge-demo.sqlite --env CLAWDESK_BUSINESS_SLUG=juniper-studio` (already done; server registered as `clawdesk-salon`).
- [x] Probe MCP bridge (local JSON-RPC probe, 2026-12-21): initialize, tools/list (exactly the three tools), services, availability (30 slots), and a booking all succeeded against `juniper-studio`; probe booking was deleted afterwards.
- [ ] Confirm OpenClaw itself exposes only the three tools (requires the `openclaw` CLI on the recording machine; not installed in this workspace).
- [ ] Run actual OpenClaw agent session to record booking: `openclaw agent --agent main --message "Use the clawdesk_salon MCP tools to book a Signature cut for Jamie on 2030-06-03 at 09:00 UTC..."` 
- [ ] Record and review a 2–3 minute video showing: agent receiving request → three tool calls → dashboard persisting booking → closing slate distinguishing sandbox from live integrations.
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
The MCP bridge passes 17/17 automated tests and a local JSON-RPC probe. Still to record from a live OpenClaw session: the agent-run tool calls, the persisted booking, and the 2–3 minute video.
