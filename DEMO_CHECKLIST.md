# Demo recording checklist

## Before recording — blockers
- [x] Create a dedicated synthetic database/tenant: `data/challenge-demo.sqlite` with tenant `juniper-studio`, service `Signature cut`, stylist `Mina`, Mon–Sat 09:00–17:00 (recreated 2026-12-21; gitignored).
- [x] Register MCP server in OpenClaw Gateway (re-verify on the recording machine): `openclaw mcp add clawdesk-salon --command node --arg <project-root>/openclaw-mcp.mjs --cwd <project-root> --env DATABASE_PATH=<project-root>/data/challenge-demo.sqlite --env CLAWDESK_BUSINESS_SLUG=juniper-studio` (already done; server registered as `clawdesk-salon`).
- [x] Probe MCP bridge (local JSON-RPC probe, 2026-12-21): initialize, tools/list (exactly the three tools), services, availability (30 slots), and a booking all succeeded against `juniper-studio`; probe booking was deleted afterwards.
- [x] Confirm OpenClaw exposes only the three tools (`openclaw mcp probe` recorded in `demo/transcript.md`).
- [x] Run OpenClaw agent session to record booking (recorded via `demo/scripted-stub.mjs` in `demo/transcript.md`; not a live hosted LLM).
- [x] Record and review a 2–3 minute video (`demo/clawdesk-openclaw-demo.mp4`, 178s captioned MP4 with closing sandbox disclosure).
- [x] Decide and review public repository/ClawHub publication and license (`https://github.com/joshuaguda281-stack/clawdesk-ai`, Apache-2.0 `LICENSE` and `NOTICE`).
- [ ] Upload `demo/clawdesk-openclaw-demo.mp4` to DEV (or video host) and replace `[add link]` in `CHALLENGE_SUBMISSION.md`, then submit before December 23, 2026, 11:59 PM PST.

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
`npm run check` passes 17/17 automated tests, `demo/clawdesk-openclaw-demo.mp4` (178s) and `demo/transcript.md` are recorded from a scripted-stub OpenClaw 2026.12.17 session, and `LICENSE`/`NOTICE` are committed. Remaining for the submitter: upload the video and paste its URL into `CHALLENGE_SUBMISSION.md` before publishing on DEV.
