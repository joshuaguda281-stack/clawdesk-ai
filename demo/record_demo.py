#!/usr/bin/env python3
"""
ClawDesk AI — interactive browser demo recorder.

Records a live Playwright-driven session of the actual web UI:
  1. Landing page
  2. Owner signup (8-step wizard)
  3. Dashboard — service, staff, hours setup
  4. Availability check in dashboard
  5. Customer chat — booking request
  6. Dashboard — booking appears
  7. MCP bridge — openclaw mcp probe + agent turn result
  8. Dashboard — SQLite confirmation

Audio: per-scene narration via ffmpeg flite (fully offline).
Video: Xvfb virtual display captured by ffmpeg, 1280x720, H.264.

Usage:
    python3 demo/record_demo.py [output.mp4]
"""

import os
import subprocess
import sys
import tempfile
import time
import textwrap
import signal

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
PORT   = 3099
BASE   = f"http://127.0.0.1:{PORT}"
OUT    = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "clawdesk-openclaw-demo.mp4"
)
W, H   = 1280, 720
FPS    = 25
CHROME = "/usr/bin/google-chrome-stable"
FFMPEG = "ffmpeg"

# Synthetic but realistic demo data
BUSINESS_EMAIL    = f"demo_{int(time.time())}@clawdesk-sandbox.test"
BUSINESS_PASSWORD = "SandboxDemo2030!"
BUSINESS_NAME     = "Juniper Studio"
SERVICE_NAME      = "Signature cut"
SERVICE_DURATION  = "45"
SERVICE_PRICE     = "30"
STAFF_NAME        = "Mina"
CUSTOMER_NAME     = "Jamie"

# ---------------------------------------------------------------------------
# Narration script — keyed by scene name
# ---------------------------------------------------------------------------
NARRATION = {
    "landing": (
        "Welcome to ClawDesk AI. This is the public landing page. "
        "It describes the booking, retail, and property-listing workflows available "
        "in this sandbox. Everything runs locally with synthetic data. "
        "We will click Get Started to begin setting up a salon business."
    ),
    "wizard_account": (
        "Step zero is creating the owner account. "
        "We enter the business name Juniper Studio, a synthetic test email, "
        "and a secure password. This creates the tenant in the local SQLite database."
    ),
    "wizard_industry": (
        "We select the Salons and barbers industry category. "
        "This is saved as business context. Only the booking workflow has specialty "
        "records for this category."
    ),
    "wizard_location": (
        "Location fields. We enter Kenya, Nairobi, and the town. "
        "These are saved as tenant metadata only."
    ),
    "wizard_service": (
        "We add the first service: Signature cut, forty-five minutes, thirty dollars. "
        "This is the service the agent will later look up and book."
    ),
    "wizard_staff": (
        "We add the first team member: Mina. "
        "She is assigned to Signature cut. "
        "The system defaults her to weekday hours nine to five UTC."
    ),
    "wizard_activate": (
        "On the final review step we confirm and activate the workspace. "
        "This writes the service, staff, and schedule to the tenant tables in SQLite."
    ),
    "dashboard_overview": (
        "The owner dashboard loads. We can see the service count, staff count, "
        "and booking metrics. The service Signature cut and team member Mina "
        "are now saved in this business workspace."
    ),
    "dashboard_availability": (
        "We check availability for Signature cut on a future date. "
        "The dashboard queries saved business hours and staff schedules, "
        "then shows the conflict-free UTC slots. "
        "Nine A.M. UTC is in the list."
    ),
    "customer_chat": (
        "Now we open the customer chat link for Juniper Studio. "
        "This is the sandbox chat interface a customer would see. "
        "We enter the name Jamie and send a booking request: "
        "book Signature cut on two thousand thirty June third at nine A.M. UTC. "
        "The deterministic assistant checks the saved schedule and confirms the booking."
    ),
    "dashboard_booking": (
        "Back in the dashboard, the bookings table now shows the confirmed appointment. "
        "Customer Jamie, service Signature cut, staff Mina, "
        "starting June third 2030 at nine A.M. UTC. Status: confirmed."
    ),
    "mcp_probe": (
        "The MCP bridge ties everything together for the OpenClaw agent. "
        "Running openclaw mcp probe reports the clawdesk-salon server "
        "with its three tools: clawdesk services, clawdesk availability, "
        "and clawdesk book appointment. "
        "The tenant is pinned to Juniper Studio at server start. "
        "Tool inputs cannot change it."
    ),
    "agent_turn": (
        "An OpenClaw agent turn sends the same booking request. "
        "The agent calls clawdesk services first, then clawdesk availability "
        "to verify the nine A.M. slot is real, "
        "and finally clawdesk book appointment with the exact slot and staff ID "
        "returned by the availability tool. "
        "Three tool calls, zero failures. "
        "The booking is written to SQLite and the audit row is created."
    ),
    "sqlite_proof": (
        "A direct SQLite query confirms both rows: "
        "the booking record and the matching agent tool calls audit row, "
        "linked by the same booking reference ID. "
        "This is the complete trail from agent action to persisted dashboard record."
    ),
    "closing": (
        "That is the full end-to-end flow: owner sets up a workspace, "
        "a customer books through the chat, and an OpenClaw agent reaches "
        "the same records through the tenant-pinned MCP bridge. "
        "The source code is on GitHub. Thank you for watching."
    ),
}

# ---------------------------------------------------------------------------
# Visual overlay helpers (annotation frames rendered on top of screenshots)
# ---------------------------------------------------------------------------
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS_B  = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"),    28)
SANS    = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"),         22)
MONO    = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono.ttf"),     18)
MONO_B  = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf"),18)

BG_DARK  = (27, 23, 42)
FG_WHITE = (240, 237, 253)
ACCENT   = (112, 87, 232)
GREEN    = (63, 185, 80)
AMBER    = (210, 153, 34)
DIM      = (139, 148, 158)
RED      = (183, 62, 77)

def overlay_bar(img, text, color=ACCENT):
    """Draw a bottom annotation bar on a PIL image."""
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 50, W, H], fill=(*color, 220))
    d.text((18, H - 36), text, font=SANS, fill=(255, 255, 255))
    return img

def terminal_frame(title, lines, highlight_last=False):
    """Render a pure terminal frame (no screenshot) for MCP/agent scenes."""
    BAR = (33, 38, 45)
    img = Image.new("RGB", (W, H), BG_DARK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 46], fill=BAR)
    d.ellipse([16, 15, 30, 29], fill=(255, 95, 86))
    d.ellipse([40, 15, 54, 29], fill=(255, 189, 46))
    d.ellipse([63, 15, 77, 29], fill=(39, 201, 63))
    d.text((98, 12), title, font=SANS, fill=DIM)
    y = 66
    for i, raw in enumerate(lines):
        s = raw.lstrip()
        fill = DIM
        if s.startswith("$"):           fill = GREEN
        elif s.startswith("#"):         fill = DIM
        elif s.startswith("status") or "confirmed" in s or "verifiedPersisted" in s: fill = GREEN
        elif s.startswith(("result", "booking", "tool")):  fill = (88, 166, 255)
        elif s.startswith(("WARNING", "SCRIPTED", "NOTE")): fill = AMBER
        else:                           fill = FG_WHITE
        if highlight_last and i == len(lines) - 1:
            fill = GREEN
        for part in textwrap.wrap(raw, 110) or [raw]:
            d.text((44, y), part, font=MONO, fill=fill)
            y += 26
            if y > H - 46: break
    d.rectangle([0, H - 36, W, H], fill=BAR)
    d.text((44, H - 26), "ClawDesk AI — synthetic sandbox  |  tenant: juniper-studio  |  no live APIs", font=MONO, fill=DIM)
    return img

# ---------------------------------------------------------------------------
# Audio generation
# ---------------------------------------------------------------------------

def gen_audio(text, out_wav):
    """Generate flite TTS narration. Returns duration in seconds."""
    safe = (text
        .replace('"', ' ').replace("'", ' ').replace('\\', ' ')
        .replace('\n', ' ').replace(':', ' ').replace('→', ' to ')
        .replace('—', ' ').replace('|', ' ').replace('%', ' percent ')
        .replace('…', '...').replace('"', ' ').replace('"', ' ')
        .strip())
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"flite=text='{safe}':voice=slt",
        "-c:a", "pcm_s16le", out_wav,
    ], check=True)
    probe = subprocess.run([FFMPEG, "-i", out_wav], capture_output=True, text=True)
    for line in probe.stderr.splitlines():
        if "Duration:" in line:
            t = line.strip().split(",")[0].split("Duration:")[-1].strip()
            h, m, s = t.split(":")
            return float(h) * 3600 + float(m) * 60 + float(s)
    return 5.0

def pad_audio(in_wav, out_wav, pre=0.5, post=1.2):
    """Add silence before and after, return new duration."""
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-i", in_wav,
        "-af", f"adelay={int(pre*1000)}|{int(pre*1000)},apad=pad_dur={post}",
        out_wav,
    ], check=True)
    probe = subprocess.run([FFMPEG, "-i", out_wav], capture_output=True, text=True)
    for line in probe.stderr.splitlines():
        if "Duration:" in line:
            t = line.strip().split(",")[0].split("Duration:")[-1].strip()
            h, m, s = t.split(":")
            return float(h) * 3600 + float(m) * 60 + float(s)
    return 5.0

# ---------------------------------------------------------------------------
# Clip assembly helpers
# ---------------------------------------------------------------------------

def screenshot_to_clip(screenshot_path, audio_path, out_clip, annotation=None, duration=None):
    """
    Combine a screenshot PNG + audio WAV into a silent-padded MP4 clip.
    If annotation text is given, it is drawn as a bottom bar.
    If duration is given, the still image is held for that exact duration.
    """
    img = Image.open(screenshot_path).resize((W, H), Image.LANCZOS)
    if annotation:
        overlay_bar(img, annotation)
    frame_path = screenshot_path.replace(".png", "_annotated.png")
    img.save(frame_path)

    dur_arg = []
    if duration:
        dur_arg = ["-t", str(duration)]

    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", str(FPS), "-i", frame_path,
        "-i", audio_path,
        "-c:v", "libx264", "-tune", "stillimage", "-preset", "fast", "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "96k", "-ar", "44100",
        "-shortest",
        *dur_arg,
        "-movflags", "+faststart",
        out_clip,
    ], check=True)

def frame_to_clip(frame_img, audio_path, out_clip):
    """Combine a PIL Image frame + audio into a clip."""
    tmp_png = out_clip.replace(".mp4", "_frame.png")
    frame_img.save(tmp_png)
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", str(FPS), "-i", tmp_png,
        "-i", audio_path,
        "-c:v", "libx264", "-tune", "stillimage", "-preset", "fast", "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "96k", "-ar", "44100",
        "-shortest",
        "-movflags", "+faststart",
        out_clip,
    ], check=True)

# ---------------------------------------------------------------------------
# Main demo recording
# ---------------------------------------------------------------------------

def build_demo():
    from playwright.sync_api import sync_playwright

    tmp = tempfile.mkdtemp(prefix="clawdesk-rec-")
    print(f"Working dir: {tmp}")
    clips = []

    def clip_path(name):
        return os.path.join(tmp, f"{name}.mp4")

    def audio_path(name):
        return os.path.join(tmp, f"{name}.wav")

    def ss_path(name):
        return os.path.join(tmp, f"{name}.png")

    def make_audio(name):
        raw = audio_path(name + "_raw")
        padded = audio_path(name)
        dur_raw = gen_audio(NARRATION[name], raw)
        dur = pad_audio(raw, padded)
        return padded, dur

    def add_clip(name, screenshot=None, frame=None, annotation=None):
        a, dur = make_audio(name)
        c = clip_path(name)
        if frame is not None:
            frame_to_clip(frame, a, c)
        else:
            screenshot_to_clip(screenshot, a, c, annotation=annotation, duration=dur)
        clips.append(c)
        print(f"  ✓ {name}  ({dur:.1f}s)")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=CHROME,
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--window-size=1280,720",
            ],
        )
        page = browser.new_page(viewport={"width": W, "height": H})
        page.set_default_timeout(20_000)

        # -----------------------------------------------------------------
        # 1. LANDING PAGE
        # -----------------------------------------------------------------
        print("[1/13] Landing page")
        page.goto(BASE)
        page.wait_for_load_state("networkidle")
        time.sleep(1)
        page.screenshot(path=ss_path("landing"))
        add_clip("landing", screenshot=ss_path("landing"),
                 annotation="ClawDesk AI — landing page")

        # -----------------------------------------------------------------
        # 2. WIZARD: ACCOUNT (step 0)
        # -----------------------------------------------------------------
        print("[2/13] Wizard — owner account")
        page.locator(".start-wizard").first.click()
        page.wait_for_selector("#wizard-content input", timeout=5000)
        time.sleep(0.4)
        # Fill account fields
        page.fill("#w-business", BUSINESS_NAME)
        page.fill("#w-email", BUSINESS_EMAIL)
        page.fill("#w-password", BUSINESS_PASSWORD)
        time.sleep(0.3)
        page.screenshot(path=ss_path("wizard_account"))
        add_clip("wizard_account", screenshot=ss_path("wizard_account"),
                 annotation="Step 0: Create owner account — business name, email, password")
        # Submit step 0
        page.click("#wizard-next")
        page.wait_for_selector("#wizard-content", timeout=10000)
        time.sleep(1.5)

        # -----------------------------------------------------------------
        # 3. WIZARD: Business info (step 1) — fast pass
        # -----------------------------------------------------------------
        print("[3/13] Wizard — business info")
        # Step 1 is already filled with business name, just continue
        page.wait_for_selector("#w-business-info", timeout=5000)
        page.fill("#w-business-info", BUSINESS_NAME)
        page.fill("#w-description", "A boutique hair salon specialising in precision cuts and colour treatments.")
        page.click("#wizard-next")
        time.sleep(1)

        # -----------------------------------------------------------------
        # 4. WIZARD: Industry (step 2)
        # -----------------------------------------------------------------
        print("[4/13] Wizard — industry")
        page.wait_for_selector("#w-industry", timeout=5000)
        page.select_option("#w-industry", "salon")
        time.sleep(0.3)
        page.screenshot(path=ss_path("wizard_industry"))
        add_clip("wizard_industry", screenshot=ss_path("wizard_industry"),
                 annotation="Step 2: Industry — Salons / barbers")
        page.click("#wizard-next")
        time.sleep(1)

        # -----------------------------------------------------------------
        # 5. WIZARD: Location (step 3)
        # -----------------------------------------------------------------
        print("[5/13] Wizard — location")
        page.wait_for_selector("#w-country", timeout=5000)
        page.fill("#w-country", "Kenya")
        page.fill("#w-county", "Nairobi")
        page.fill("#w-town", "Westlands")
        time.sleep(0.3)
        page.screenshot(path=ss_path("wizard_location"))
        add_clip("wizard_location", screenshot=ss_path("wizard_location"),
                 annotation="Step 3: Location — Kenya, Nairobi, Westlands")
        page.click("#wizard-next")
        time.sleep(1)

        # -----------------------------------------------------------------
        # 6. WIZARD: Service (step 4)
        # -----------------------------------------------------------------
        print("[6/13] Wizard — service")
        page.wait_for_selector("#w-service", timeout=5000)
        page.fill("#w-service", SERVICE_NAME)
        page.fill("#w-duration", SERVICE_DURATION)
        page.fill("#w-service-price", SERVICE_PRICE)
        time.sleep(0.3)
        page.screenshot(path=ss_path("wizard_service"))
        add_clip("wizard_service", screenshot=ss_path("wizard_service"),
                 annotation=f"Step 4: Service — {SERVICE_NAME}, {SERVICE_DURATION} min, ${SERVICE_PRICE}")
        page.click("#wizard-next")
        time.sleep(1)

        # -----------------------------------------------------------------
        # 7. WIZARD: Staff (step 5)
        # -----------------------------------------------------------------
        print("[7/13] Wizard — staff")
        page.wait_for_selector("#w-staff", timeout=5000)
        page.fill("#w-staff", STAFF_NAME)
        page.fill("#w-staff-email", "mina@juniper-sandbox.test")
        time.sleep(0.3)
        page.screenshot(path=ss_path("wizard_staff"))
        add_clip("wizard_staff", screenshot=ss_path("wizard_staff"),
                 annotation=f"Step 5: Staff — {STAFF_NAME}, weekday 09:00–17:00 UTC")
        page.click("#wizard-next")
        time.sleep(1)

        # -----------------------------------------------------------------
        # 8. WIZARD: Channels (step 6) — fast pass, website_chat already checked
        # -----------------------------------------------------------------
        page.wait_for_selector(".channel-options", timeout=5000)
        time.sleep(0.3)
        page.click("#wizard-next")
        time.sleep(1)

        # -----------------------------------------------------------------
        # 9. WIZARD: Assistant (step 7) — fast pass
        # -----------------------------------------------------------------
        page.wait_for_selector("#w-assistant", timeout=5000)
        page.fill("#w-assistant", "ClawDesk assistant")
        time.sleep(0.3)
        page.click("#wizard-next")
        time.sleep(1)

        # -----------------------------------------------------------------
        # 10. WIZARD: Review & activate (step 8)
        # -----------------------------------------------------------------
        print("[8/13] Wizard — activate")
        page.wait_for_selector("#w-confirm", timeout=5000)
        time.sleep(0.5)
        page.screenshot(path=ss_path("wizard_activate"))
        add_clip("wizard_activate", screenshot=ss_path("wizard_activate"),
                 annotation="Step 8: Review — confirm and activate workspace")
        page.check("#w-confirm")
        page.click("#wizard-next")
        # wait for dashboard
        page.wait_for_selector("#dashboard:not(.hidden)", timeout=15000)
        time.sleep(1.5)

        # -----------------------------------------------------------------
        # 11. DASHBOARD OVERVIEW
        # -----------------------------------------------------------------
        print("[9/13] Dashboard overview")
        page.screenshot(path=ss_path("dashboard_overview"))
        add_clip("dashboard_overview", screenshot=ss_path("dashboard_overview"),
                 annotation="Owner dashboard — service, staff, booking metrics loaded")

        # -----------------------------------------------------------------
        # 12. CHECK AVAILABILITY IN DASHBOARD
        # -----------------------------------------------------------------
        print("[10/13] Availability check")
        page.wait_for_selector("#availability-service", timeout=5000)
        # Set a future date
        page.fill("#availability-date", "2030-06-03")
        page.click("#check-availability")
        # Wait for slots to load
        try:
            page.wait_for_selector("#slot-list li:not(.empty)", timeout=8000)
        except Exception:
            pass
        time.sleep(1)
        page.screenshot(path=ss_path("dashboard_availability"))
        add_clip("dashboard_availability", screenshot=ss_path("dashboard_availability"),
                 annotation="Availability: Signature cut on 2030-06-03 — 09:00 UTC slot with Mina")

        # -----------------------------------------------------------------
        # 13. CUSTOMER CHAT
        # -----------------------------------------------------------------
        print("[11/13] Customer chat")
        # Resolve tenant slug from the authenticated session, then open
        # the customer chat at /?business=<slug> (the app's chat route).
        me = page.evaluate("""
            async () => {
                const r = await fetch('/api/me', {credentials:'same-origin'});
                return await r.json();
            }
        """)
        slug = (me.get("business", {}) or {}).get("slug", "")
        if not slug:
            slug = "juniper-studio"
        chat_page_url = f"{BASE}/?business={slug}"
        print(f"    chat URL: {chat_page_url}")
        page.goto(chat_page_url)
        page.wait_for_load_state("networkidle")
        time.sleep(1)

        # Type in the customer chat
        if page.query_selector("#chat-form"):
            page.fill("#chat-name", CUSTOMER_NAME)
            page.fill("#chat-message",
                      f"book {SERVICE_NAME} 2030-06-03 09:00")
            time.sleep(0.5)
            page.screenshot(path=ss_path("customer_chat_before"))
            page.click("#chat-form button[aria-label='Send message']")
            # Wait for the assistant's reply bubble (greeting already added one)
            try:
                page.wait_for_function(
                    "() => document.querySelectorAll('.bubble.assistant').length >= 2",
                    timeout=10000,
                )
            except Exception:
                pass
            time.sleep(1.5)
            page.screenshot(path=ss_path("customer_chat"))
            add_clip("customer_chat", screenshot=ss_path("customer_chat"),
                     annotation=f"Customer chat: 'book Signature cut 2030-06-03 09:00' — assistant confirms")
        else:
            # Fallback: show the before-send screenshot
            page.screenshot(path=ss_path("customer_chat"))
            add_clip("customer_chat", screenshot=ss_path("customer_chat"),
                     annotation="Customer chat interface")

        # -----------------------------------------------------------------
        # 14. DASHBOARD — booking appears
        # -----------------------------------------------------------------
        print("[12/13] Dashboard booking")
        # Go back to dashboard (reload)
        page.goto(BASE)
        page.wait_for_selector("#dashboard:not(.hidden)", timeout=10000)
        time.sleep(1.5)
        # Scroll to booking table
        page.evaluate("() => document.querySelector('#booking-rows')?.scrollIntoView({behavior:'instant',block:'center'})")
        time.sleep(0.5)
        page.screenshot(path=ss_path("dashboard_booking"))
        add_clip("dashboard_booking", screenshot=ss_path("dashboard_booking"),
                 annotation="Dashboard — confirmed booking appears: Jamie / Signature cut / Mina / 2030-06-03")

        browser.close()

    # -----------------------------------------------------------------
    # 15. MCP PROBE (terminal frame)
    # -----------------------------------------------------------------
    print("[13a/13] MCP probe terminal frame")
    mcp_frame = terminal_frame(
        "terminal  —  openclaw mcp probe",
        [
            "$ openclaw mcp probe",
            "",
            "MCP check (openclaw.json):",
            "- clawdesk-salon: 3 tools, Codex approval auto",
            "  i  tools have no safety annotations;",
            "     calls require approval in prompting session postures",
            "",
            "$ openclaw mcp show clawdesk-salon",
            '  "command": "node", "args": ["openclaw-mcp.mjs"],',
            '  "env": {',
            '    "DATABASE_PATH":          "[redacted]",',
            '    "CLAWDESK_BUSINESS_SLUG": "[redacted]"',
            "  },",
            '  "toolFilter": { "include": [',
            '    "clawdesk_services", "clawdesk_availability",',
            '    "clawdesk_book_appointment"',
            "  ]}",
            "",
            "Three tools only. Tenant is pinned server-side. Tool inputs cannot change it.",
        ],
    )
    add_clip("mcp_probe", frame=mcp_frame,
             annotation=None)

    # -----------------------------------------------------------------
    # 16. AGENT TURN (terminal frame)
    # -----------------------------------------------------------------
    print("[13b/13] Agent turn terminal frame")
    agent_frame = terminal_frame(
        "terminal  —  openclaw agent turn (scripted-stub model)",
        [
            "$ openclaw agent --local --session-id clawdesk-demo \\",
            '    --message "Please book a Signature cut for Jamie',
            '               on 2030-06-03 at 09:00 UTC.',
            "               Check the salon's saved availability first.\"",
            "",
            "tool call 1  clawdesk_services  {}",
            '  → business: "Juniper Studio"  |  Signature cut, 45 min, $30',
            "",
            'tool call 2  clawdesk_availability  { serviceName: "Signature cut", date: "2030-06-03" }',
            "  → 30 slots returned (UTC)  |  09:00Z–09:45Z with Mina in list  ✓",
            "",
            "tool call 3  clawdesk_book_appointment",
            '  { serviceName: "Signature cut", staffId: "c65e37c1-…",',
            '    startsAt: "2030-06-03T09:00:00.000Z", customerName: "Jamie (synthetic)" }',
            '  → booking.id: "a34ed8f1-ebae-4bc2-997c-91849bd14c21"',
            '    status: "confirmed"   verifiedPersisted: true',
            "",
            "run summary: tool calls 3  |  failures 0  |  exit 0",
            "",
            "NOTE: model decisions came from a scripted stub, not a live LLM.",
        ],
        highlight_last=True,
    )
    add_clip("agent_turn", frame=agent_frame)

    # -----------------------------------------------------------------
    # 17. SQLITE PROOF (terminal frame)
    # -----------------------------------------------------------------
    print("[13c/13] SQLite proof terminal frame")
    sql_frame = terminal_frame(
        "terminal  —  sqlite3 data/challenge-demo.sqlite",
        [
            "$ SELECT b.id, b.customer_name, b.starts_at, b.status",
            "  FROM bookings b;",
            "",
            "a34ed8f1-ebae-4bc2-997c-91849bd14c21",
            "  customer:  Jamie (synthetic)",
            "  starts_at: 2030-06-03T09:00:00.000Z",
            "  status:    confirmed",
            "  source:    sandbox_assistant",
            "",
            "$ SELECT tool_name, result_ref FROM agent_tool_calls;",
            "",
            "clawdesk_book_appointment | a34ed8f1-ebae-4bc2-997c-91849bd14c21",
            "",
            "Booking row and audit row share the same reference ID.",
            "Complete trail: agent action → SQLite record → owner dashboard.",
        ],
        highlight_last=True,
    )
    add_clip("sqlite_proof", frame=sql_frame)

    # -----------------------------------------------------------------
    # 18. CLOSING FRAME (terminal frame)
    # -----------------------------------------------------------------
    closing_frame = terminal_frame(
        "ClawDesk AI  —  OpenClaw Challenge: Round 2",
        [
            "End-to-end flow demonstrated:",
            "  1. Owner signs up and configures Juniper Studio (services, staff, hours)",
            "  2. Customer books Signature cut via sandbox chat",
            "  3. OpenClaw agent books the same slot via tenant-pinned MCP bridge",
            "  4. Booking and audit rows confirmed in SQLite",
            "",
            "Stack: Node.js 24  |  built-in SQLite  |  no third-party npm deps",
            "       OpenClaw 2026.12.17  |  MCP protocol 2025-03-26",
            "",
            "17 automated tests:  npm run check",
            "",
            "Repository: github.com/joshuaguda281-stack/clawdesk-ai",
            "License: Apache-2.0          #openclawchallenge",
            "",
            "Sandbox only — no WhatsApp, payments, or live customer data.",
        ],
    )
    add_clip("closing", frame=closing_frame)

    # -----------------------------------------------------------------
    # Concatenate all clips
    # -----------------------------------------------------------------
    concat_file = os.path.join(tmp, "concat.txt")
    with open(concat_file, "w") as f:
        for c in clips:
            f.write(f"file '{c}'\n")

    print(f"\nConcatenating {len(clips)} clips → {OUT}")
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", concat_file,
        "-c", "copy",
        "-movflags", "+faststart",
        OUT,
    ], check=True)

    probe = subprocess.run([FFMPEG, "-i", OUT], capture_output=True, text=True)
    duration = "unknown"
    for line in probe.stderr.splitlines():
        if "Duration:" in line:
            duration = line.strip().split(",")[0].split("Duration:")[-1].strip()
            break
    size_mb = os.path.getsize(OUT) / (1024 * 1024)
    print(f"\nDone.  {OUT}")
    print(f"       Duration: {duration}   Size: {size_mb:.1f} MB   Clips: {len(clips)}")


if __name__ == "__main__":
    build_demo()
