# Demo script — narrated interactive screencast

**Status: recorded.** The video `demo/clawdesk-openclaw-demo.mp4` (3 min 37 s)
is a narrated Playwright screencast of the real web UI, captured against a live
local server and a throwaway SQLite database. It replaces the earlier blocked
plan and the static captioned render.

## What the recording shows, in order

1. **Landing page** — the public homepage and its sandbox disclosures.
2. **Owner signup** — the full wizard: owner account, business information,
   industry (Salons / barbers), location, first service (Signature cut, 45 min,
   $30), first staff member (Mina), channel preferences, assistant setup, and
   the review step with owner-confirmed activation.
3. **Dashboard** — saved service, staff, and metric tiles.
4. **Availability check** — slots for 2030-06-03, including 09:00 UTC with Mina.
5. **Customer chat** — `/?business=<slug>`: the message
   `book Signature cut 2030-06-03 09:00` and the assistant's real confirmation.
   This request created the booking live during recording.
6. **Dashboard proof** — the confirmed booking for Jamie in the bookings table.
7. **OpenClaw scenes** — terminal frames for `openclaw mcp probe`, the agent
   turn's three tool calls, and the SQLite booking and audit rows, taken from
   `demo/transcript.md`.

## Honesty rules for this recording

- Browser scenes must be genuine interactions with the running server. Do not
  stage HTML or edit screenshots to add data.
- The OpenClaw terminal scenes restate the recorded stub-driven run and must
  keep the on-screen note that the model was scripted, not a live LLM.
- Use a disposable database and fictional names, emails, and prices only.
- Never include gateway configuration, API keys, real customer data, cookies,
  or private conversation logs.

## Reproduce

~~~sh
PORT=3099 DATABASE_PATH=/tmp/clawdesk-demo-video.sqlite npm run dev &
python3 demo/record_demo.py
~~~

Requirements: Python 3 with `playwright` and `pillow`, system Chrome or
Chromium, and ffmpeg built with libflite and libmp3lame.
