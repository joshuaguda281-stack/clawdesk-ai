# Demo assets

| File | What it is |
|------|------------|
| `clawdesk-openclaw-demo.mp4` | 3-minute-37-second narrated screencast of the real web UI (see below). |
| `record_demo.py` | Records the screencast with Playwright (system Chrome) plus ffmpeg `flite` narration. |
| `transcript.md` | The MCP/agent run's commands, tool calls, results, and database evidence. |
| `scripted-stub.mjs` | Scripted OpenAI-compatible endpoint. **Not a live model.** It drives tool calls in a fixed order. |
| `openclaw-stub-provider.json5` | OpenClaw config patch that registers the stub as the provider. |
| `run-agent-turn.sh` | One agent turn, as run for the recording. |

## The screencast (`record_demo.py`)

The video shows the interactive application from start to finish against a live
local server and a throwaway SQLite file:

1. Public landing page.
2. Owner signup through the full wizard: account, business info, industry
   (Salons / barbers), location, service (Signature cut, 45 min, $30), staff
   (Mina), channels, assistant, review, and activation.
3. Owner dashboard with saved service, staff, and metrics.
4. Availability check for 2030-06-03 showing the 09:00 UTC slot with Mina.
5. Customer chat at `/?business=<slug>`: the message
   `book Signature cut 2030-06-03 09:00` and the assistant's confirmation.
6. Dashboard showing the persisted confirmed booking.
7. MCP probe, the agent turn's three tool calls, and the SQLite booking plus
   audit rows (terminal frames from `transcript.md`).

Every browser scene is a real Playwright-driven interaction with the running
server; nothing is staged HTML. Narration is synthesized offline with ffmpeg's
flite filter. The terminal scenes restate the recorded stub-driven run and say
so on screen.

Reproduce the screencast:

~~~sh
PORT=3099 DATABASE_PATH=/tmp/clawdesk-demo-video.sqlite npm run dev &
python3 demo/record_demo.py
~~~

Requirements: Python 3 with `playwright` and `pillow`, system Chrome or
Chromium, and ffmpeg built with libflite and libmp3lame.

## Reproduce the agent turn
1. Node.js 24 and npm. Install OpenClaw `2026.12.17` into an isolated home (`HOME=...`), not your everyday profile.
2. Seed the synthetic tenant and database as described in `SETUP.md`.
3. `openclaw mcp add clawdesk-salon --command <node24> --arg <repo>/openclaw-mcp.mjs --cwd <repo> --env DATABASE_PATH=<repo>/data/challenge-demo.sqlite --env CLAWDESK_BUSINESS_SLUG=juniper-studio --include clawdesk_services,clawdesk_availability,clawdesk_book_appointment`
4. Start the stub: `node demo/scripted-stub.mjs` (listens on 127.0.0.1:8787).
5. Apply the provider: `openclaw config patch --file demo/openclaw-stub-provider.json5`, then `openclaw models set scripted-stub/scripted-stub`.
6. Run `demo/run-agent-turn.sh`. Check the database for the booking.

The booking is persisted in the local demo database, which is gitignored.
