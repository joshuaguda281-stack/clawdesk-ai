# OpenClaw session transcript: salon booking through the clawdesk-salon MCP bridge

Recorded 2026-12-21 (UTC) against the synthetic tenant `juniper-studio`.

**Read this first.** The model's decisions came from a scripted local stub (`scripted-stub.mjs`, an OpenAI-compatible endpoint on 127.0.0.1). It asks for the three tools in a fixed order. It is not a live language model. The OpenClaw 2026.12.17 runtime, the MCP stdio transport, the three tool executions, the server-side revalidation, and the SQLite writes are real.

## 1. MCP server registration and discovery

```
$ openclaw mcp probe
MCP check (openclaw.json):
- clawdesk-salon: 3 tools, Codex approval auto
  i tools have no safety annotations; calls require approval in prompting session postures
```

Registered server (paths and env values redacted):
```
"command": "node", "args": ["openclaw-mcp.mjs"]
"toolFilter": { "include": ["clawdesk_services", "clawdesk_availability", "clawdesk_book_appointment"] }
```

## 2. Agent turn

```
$ openclaw agent --local --session-id clawdesk-demo-final --message "Please book a Signature cut for Jamie on 2030-06-03 at 09:00 UTC. Check the salon's saved availability first." --json
```

OpenClaw run summary:
```
"toolSummary": {
  "calls": 3,
  "tools": [
    "clawdesk-salon__clawdesk_services",
    "clawdesk-salon__clawdesk_availability",
    "clawdesk-salon__clawdesk_book_appointment"
  ],
  "failures": 0
}
"finalAssistantMessageRawText": "Booked: Signature cut with Mina on 2030-06-03 at 09:00 UTC, reference a34ed8f1-ebae-4bc2-997c-91849bd14c21."
```

## 3. Tool calls

| # | Tool | Arguments | Result |
|---|------|-----------|--------|
| 1 | `clawdesk_services` | `{}` | Juniper Studio; Signature cut, 45 min, 3000 cents |
| 2 | `clawdesk_availability` | `{"serviceName":"Signature cut","date":"2030-06-03"}` | 30 slots before booking, UTC. Includes 09:00Z–09:45Z with staff Mina (`c65e37c1-61db-437e-b097-8e644bd450d3`) |
| 3 | `clawdesk_book_appointment` | `{"serviceName":"Signature cut","staffId":"c65e37c1-61db-437e-b097-8e644bd450d3","startsAt":"2030-06-03T09:00:00.000Z","customerName":"Jamie (synthetic)"}` | `booking.id` a34ed8f1-ebae-4bc2-997c-91849bd14c21, status confirmed, `verifiedPersisted: true` |

Note on call 2: the slot count of 30 comes from an earlier read of the same tenant and date, before this booking. The stub's own log truncates long results, so the complete list is not reproduced here.

## 4. Persisted state

```
SELECT b.id, b.customer_name, b.starts_at, b.status, b.source FROM bookings b;
a34ed8f1-ebae-4bc2-997c-91849bd14c21 | Jamie (synthetic) | 2030-06-03T09:00:00.000Z | confirmed | sandbox_assistant

SELECT tool_name, result_ref FROM agent_tool_calls;
clawdesk_book_appointment | a34ed8f1-ebae-4bc2-997c-91849bd14c21
```

## 5. Limits of this run
- Model decisions are scripted, so this does not show a model choosing tools.
- A run with a live hosted model has not been performed. That needs a funded provider account.
- The dashboard view is shown in the screencast (`demo/clawdesk-openclaw-demo.mp4`, recorded with Playwright against a live server), not in this text transcript.
