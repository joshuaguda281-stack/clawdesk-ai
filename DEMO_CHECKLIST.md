# Demo recording checklist

## Before recording — blockers
- [x] Create a dedicated synthetic database/tenant: `data/challenge-demo.sqlite` with tenant `juniper-studio`, service `Signature cut`, stylist `Mina`, Mon–Sat 09:00–17:00 (recreated 2026-12-21; gitignored).
- [ ] Register MCP server in OpenClaw Gateway: `openclaw mcp add clawdesk-salon --command node --arg /home/icy/clawdesk-ai/openclaw-mcp.mjs --cwd /home/icy/clawdesk-ai --env DATABASE_PATH=/home/icy/clawdesk-ai/data/challenge-demo.sqlite --env CLAWDESK_BUSINESS_SLUG=juniper-studio` (already done; server registered as `clawdesk-salon`).
- [x] Probe MCP bridge (local JSON-RPC probe, 2026-12-21): initialize, tools/list (exactly the three tools), services, availability (30 slots), and a booking all succeeded against `juniper-studio`; probe booking was deleted afterwards.
- [ ] Confirm OpenClaw itself exposes only the three tools (requires the `openclaw` CLI on the recording machine; not installed in this workspace).
- [ ] Run actual OpenClaw agent session to record booking: `openclaw agent --agent main --message "Use the clawdesk_salon MCP tools to book a Signature cut for Jamie on 2030-06-03 at 09:00 UTC..."` (blocked: OpenAI `gpt-6-luna` credit balance exhausted — billing error ⚠️. Resolution requires topping up account or switching to a funded model, then re-running the agent session.)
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
NOT READY TO PUBLISH. The MCP bridge passes 17/17 automated tests and a live local probe. No OpenClaw model tool call has been made because the OpenAI `gpt-6-luna` credit balance is exhausted. The 2–3 minute video and transcript are not produced. The homepage, wizard, demo page, and local booking app alone are not sufficient to claim a valid OpenClaw Challenge entry.
