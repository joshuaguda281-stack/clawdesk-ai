# 2–3 minute demo script — salon booking

**Status: blocked as a challenge demo.** A tenant-pinned MCP bridge is implemented and protocol/persistence-tested, but the local OpenClaw Gateway is not configured to load it and no model-invoked booking has been verified. Do not present the website assistant or MCP contract test as an OpenClaw run. First configure a dedicated synthetic tenant, probe the three tools in OpenClaw, and verify an actual model tool call. The script below remains a recording plan; blocked steps cannot honestly be shown today.

## Recording plan (about 2:30 after the blocker is resolved)

**0:00–0:15 — Problem and boundary**
“Small salons spend time answering repeated service and availability questions. This demo uses synthetic data in a local sandbox. No real customers, messages, or payments are involved.” Show the ClawDesk landing page and sandbox label.

**0:15–0:40 — Owner configures salon**
Create a disposable owner account. Select Salons / barbers; enter fictional business Juniper Studio; add service Signature cut, duration 45 minutes, and a clearly labeled example price; add fictional stylist Mina; set weekday hours. Review and activate. Show saved service, staff, and schedule in the dashboard.

**0:40–1:00 — OpenClaw receives the request [BLOCKED UNTIL IMPLEMENTED]**
In the real OpenClaw agent session, ask: “Please book a Signature cut for Jamie on 2030-06-03 at 09:00 UTC. Check the salon's actual saved availability first.” The recording must show the agent choosing tenant-scoped service lookup and availability tools. Do not stage or claim a tool result unless the real call is visible.

**1:00–1:35 — Verify and execute [BLOCKED UNTIL IMPLEMENTED]**
Show OpenClaw checking the stored schedule and available slot, then invoking the narrowly scoped booking tool with customer name, service, slot, and time. Capture the real tool response/reference. If unavailable, the agent must refuse that slot and offer a verified alternative; it must not invent availability.

**1:35–2:05 — Prove persisted state [BLOCKED UNTIL IMPLEMENTED]**
Refresh the dashboard and show the same booking persisted in the application database. Show the corresponding OpenClaw tool execution trace and tenant scope. Do not show another tenant's records.

**2:05–2:30 — Close with honest scope**
“ClawDesk records the booking in its local sandbox. WhatsApp, payments, reminders, and live customer messaging are not connected.”

## Current-app-only fallback (not valid OpenClaw proof)
Until the bridge exists, an internal-review recording may demonstrate the existing app workflow only: create a test salon, configure service/staff/hours, open its customer chat link, send a booking request in the app's required format, and show the booking in the dashboard. Caption it “ClawDesk sandbox workflow; no OpenClaw runtime integration.” This does not satisfy the challenge's meaningful-use requirement.

Use a disposable isolated database and fictional names/emails only. Never include gateway configuration, API keys, real customer data, cookies, or private conversation logs.
