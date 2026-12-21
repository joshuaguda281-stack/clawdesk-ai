# Demo assets

| File | What it is |
|------|------------|
| `clawdesk-openclaw-demo.mp4` | 178-second captioned demo (no narration). Terminal output is taken from a real run. |
| `transcript.md` | The run's commands, tool calls, results, and database evidence. |
| `build_video.py` | Renders the MP4. Needs `pillow` and `imageio-ffmpeg`. |
| `scripted-stub.mjs` | Scripted OpenAI-compatible endpoint. **Not a live model.** It drives tool calls in a fixed order. |
| `openclaw-stub-provider.json5` | OpenClaw config patch that registers the stub as the provider. |
| `run-agent-turn.sh` | One agent turn, as run for the recording. |

## Reproduce
1. Node.js 24 and npm. Install OpenClaw `2026.12.17` into an isolated home (`HOME=...`), not your everyday profile.
2. Seed the synthetic tenant and database as described in `SETUP.md`.
3. `openclaw mcp add clawdesk-salon --command <node24> --arg <repo>/openclaw-mcp.mjs --cwd <repo> --env DATABASE_PATH=<repo>/data/challenge-demo.sqlite --env CLAWDESK_BUSINESS_SLUG=juniper-studio --include clawdesk_services,clawdesk_availability,clawdesk_book_appointment`
4. Start the stub: `node demo/scripted-stub.mjs` (listens on 127.0.0.1:8787).
5. Apply the provider: `openclaw config patch --file demo/openclaw-stub-provider.json5`, then `openclaw models set scripted-stub/scripted-stub`.
6. Run `demo/run-agent-turn.sh`. Check the database for the booking.

The booking is persisted in the local demo database, which is gitignored.
