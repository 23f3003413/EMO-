import os
import re
import asyncio
import threading
import json
import httpx
import gradio as gr
from dotenv import load_dotenv

load_dotenv()

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Syne:wght@700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }

:root {
  --orange:      #FF5A1F;
  --orange-lt:   #FF7A45;
  --orange-pale: #FFF4ED;
  --gray-50:     #F9FAFB;
  --gray-100:    #F3F4F6;
  --gray-200:    #E5E7EB;
  --gray-300:    #D1D5DB;
  --gray-400:    #9CA3AF;
  --gray-500:    #6B7280;
  --gray-700:    #374151;
  --gray-900:    #0F172A;
  --green:       #10B981;
  --white:       #FFFFFF;
}

/* ── Force light mode & Kill Gradio Defaults ─────────────────── */
body, .gradio-container, .dark, .dark body, .dark .gradio-container {
  background: var(--gray-50) !important;
  background-color: var(--gray-50) !important;
  font-family: 'Inter', sans-serif !important;
  max-width: 100% !important;
  width: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
  min-height: 100vh !important;
  color: var(--gray-900) !important;
}

.gradio-container > .main,
.gradio-container > .main > .wrap {
  padding: 0 !important;
  gap: 0 !important;
  max-width: 100% !important;
  display: flex;
  flex-direction: column;
  height: 100vh;
}
footer, .footer, #footer, .built-with, .svelte-1ow59ne, .show-api { display: none !important; }
.gap, .gr-row { gap: 0 !important; }
.gr-box, .gr-form, .gr-panel {
  border: none !important;
  box-shadow: none !important;
  background: transparent !important;
}

/* ── App Layout ──────────────────────────────────────────────── */
#app-body {
  display: flex !important;
  flex-direction: row !important;
  height: calc(100vh - 78px) !important;
  overflow: hidden !important;
}

/* ── Sidebar ─────────────────────────────────────────────────── */
#sidebar {
  background: var(--white) !important;
  border-right: 1px solid var(--gray-200) !important;
  overflow-y: auto !important;
  height: 100% !important;
  display: flex !important;
  flex-direction: column !important;
}

.sidebar-label {
  display: block !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
  color: var(--gray-400) !important;
  padding: 24px 24px 12px !important;
  font-family: 'Inter', sans-serif !important;
}

#sidebar .gr-button {
  background: transparent !important;
  background-color: transparent !important;
  border: none !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  color: var(--gray-700) !important;
  padding: 12px 24px !important;
  text-align: left !important;
  justify-content: flex-start !important;
  cursor: pointer !important;
  transition: all 0.2s ease !important;
  box-shadow: none !important;
  border-radius: 0 !important;
}
#sidebar .gr-button:hover {
  background: var(--gray-50) !important;
  color: var(--gray-900) !important;
  padding-left: 30px !important;
}

#sidebar-bottom {
  border-top: 1px solid var(--gray-100) !important;
  background: var(--gray-50) !important;
  flex-grow: 1;
  padding-bottom: 24px !important;
  margin-top: 10px !important;
}

#sidebar .refine-btn.gr-button {
  background: var(--white) !important;
  border: 1px solid var(--gray-200) !important;
  border-radius: 8px !important;
  font-size: 13px !important;
  color: var(--gray-500) !important;
  padding: 10px 16px !important;
  margin: 6px 24px !important;
  width: calc(100% - 48px) !important;
  box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
}
#sidebar .refine-btn.gr-button:hover {
  border-color: var(--gray-300) !important;
  color: var(--gray-700) !important;
  padding-left: 16px !important;
}

/* ── Main column ─────────────────────────────────────────────── */
#main-col {
  background: var(--gray-50) !important;
  display: flex !important;
  flex-direction: column !important;
  height: 100% !important;
  position: relative !important;
  justify-content: space-between !important;
}

/* ── Chatbot ─────────────────────────────────────────────────── */
#chatbot {
  background: transparent !important;
  background-color: transparent !important;
  border: none !important;
  flex-grow: 1 !important;
  overflow-y: auto !important;
}
.dark #chatbot, .dark #chatbot > div { background: transparent !important; }

#chatbot .message-wrap {
  width: 100% !important;
  max-width: 800px !important;
  margin: 0 auto !important;
}

#chatbot .user.message .bubble-wrap {
  background: var(--orange) !important;
  color: #FFFFFF !important;
  -webkit-text-fill-color: #FFFFFF !important;
  border-radius: 18px 18px 4px 18px !important;
  padding: 14px 20px !important;
  font-size: 15px !important;
  font-weight: 500 !important;
  box-shadow: 0 4px 14px rgba(255,90,31,0.2) !important;
}

#chatbot .bot.message .bubble-wrap {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 10px 0 !important;
  color: var(--gray-900) !important;
  -webkit-text-fill-color: var(--gray-900) !important;
  font-size: 15px !important;
  line-height: 1.7 !important;
  width: 100% !important;
  max-width: 100% !important;
}
#chatbot .bot.message h3 {
  font-family: 'Syne', sans-serif !important;
  color: var(--gray-900) !important;
  font-size: 13px !important;
  font-weight: 800 !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
  margin: 20px 0 10px !important;
  border-left: 3px solid var(--orange) !important;
  padding-left: 12px !important;
}
#chatbot .bot.message hr { border-top: 1px solid var(--gray-200) !important; margin: 16px 0 !important; }

/* ── Input Box ───────────────────────────────────────────────── */
#input-container {
  padding: 10px 40px 30px !important;
  background: transparent !important;
  display: flex;
  flex-direction: column;
  align-items: center;
}

#input-box {
  background: var(--white) !important;
  background-color: var(--white) !important;
  border: 1px solid var(--gray-200) !important;
  border-radius: 16px !important;
  padding: 8px 8px 8px 24px !important;
  display: flex !important;
  align-items: center !important;
  width: 100% !important;
  max-width: 800px !important;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03) !important;
  transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}
#input-box:focus-within {
  border-color: var(--orange-lt) !important;
  box-shadow: 0 4px 20px rgba(255,90,31,0.08) !important;
}

#msg-input {
  flex-grow: 1 !important;
  border: none !important;
  background: transparent !important;
  box-shadow: none !important;
}

#msg-input textarea {
  background: transparent !important;
  background-color: transparent !important;
  border: none !important;
  color: #0F172A !important;
  -webkit-text-fill-color: #0F172A !important;
  font-size: 15px !important;
  font-family: 'Inter', sans-serif !important;
  font-weight: 500 !important;
  padding: 12px 0 !important;
  resize: none !important;
  box-shadow: none !important;
}
#msg-input textarea:focus { outline: none !important; }
#msg-input textarea::placeholder {
  color: #9CA3AF !important;
  -webkit-text-fill-color: #9CA3AF !important;
}

#send-btn {
  background: var(--orange) !important;
  border: none !important;
  border-radius: 12px !important;
  color: var(--white) !important;
  -webkit-text-fill-color: var(--white) !important;
  font-family: 'Inter', sans-serif !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  letter-spacing: 0.05em !important;
  text-transform: uppercase !important;
  padding: 14px 28px !important;
  cursor: pointer !important;
  margin-left: 12px !important;
  min-width: 120px !important;
}
#send-btn:hover { background: #E04A11 !important; }

#hint-bar {
  text-align: center !important;
  padding-top: 16px !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.12em !important;
  text-transform: uppercase !important;
  color: var(--gray-400) !important;
  background: transparent !important;
}

div[data-testid="chatbot-toolbar"], button[aria-label="Copy"] { display: none !important; }
"""

HEADER_HTML = """
<style>
  @keyframes pulse-live { 0%,100%{opacity:1} 50%{opacity:0.4} }
</style>
<div style="
  background: linear-gradient(90deg, #F97316 0%, #EA580C 100%);
  padding: 16px 32px; display: flex; align-items: center;
  justify-content: space-between; width: 100%;
  position: relative; z-index: 50; overflow: hidden;
">
  <div style="position:absolute;top:-40px;right:120px;width:160px;height:160px;background:rgba(255,255,255,0.06);border-radius:50%;pointer-events:none;"></div>

  <div style="display:flex;align-items:center;gap:16px;z-index:2;">
    <div style="width:48px;height:48px;border-radius:12px;
      background:rgba(255,255,255,0.18);border:1px solid rgba(255,255,255,0.28);
      display:flex;align-items:center;justify-content:center;
      box-shadow:0 4px 12px rgba(0,0,0,0.10);">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none"
        stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21.5 4s-2 .5-3.5 2L14.5 9.5 6.3 7.7 4.6 9l5.4 3.1L7 15.1l-2.6-.9L3 15.6l3.5 2.1 2.1 3.5 1.4-1.4-.9-2.6 3-3 3.1 5.4z"/>
      </svg>
    </div>
    <div>
      <div style="font-family:'Syne',sans-serif;font-size:24px;font-weight:800;color:#FFFFFF;line-height:1;">EMO𓉴</div>
      <div style="font-family:'Inter',sans-serif;font-size:11px;font-weight:700;color:rgba(255,255,255,0.85);letter-spacing:0.12em;text-transform:uppercase;margin-top:4px;">AI Travel Planner</div>
    </div>
  </div>

  <div style="display:flex;align-items:center;gap:12px;z-index:2;">
    <div style="padding:8px 16px;background:rgba(255,255,255,0.15);border:1px solid rgba(255,255,255,0.2);border-radius:999px;font-size:13px;font-weight:600;color:#FFFFFF;font-family:'Inter',sans-serif;">
      <span style="opacity:0.8;font-weight:400;">by </span>OpenAI · OpenTripMap · Tavily
    </div>
    <div style="display:flex;align-items:center;gap:8px;padding:8px 16px;background:rgba(255,255,255,0.15);border:1px solid rgba(255,255,255,0.2);border-radius:999px;">
      <span style="width:8px;height:8px;border-radius:50%;background:#86EFAC;display:inline-block;box-shadow:0 0 8px #86EFAC;animation:pulse-live 2s infinite;"></span>
      <span style="font-size:13px;font-weight:700;color:#FFFFFF;font-family:'Inter',sans-serif;">Live</span>
    </div>
  </div>
</div>
"""


def make_progress_html(step: int = 0) -> str:
    stages = [("Places", 1), ("Budget", 2), ("Itinerary", 3)]
    items = ""
    for i, (label, s) in enumerate(stages):
        if step >= s:
            icon = '''<svg width="22" height="22" viewBox="0 0 24 24" fill="#10B981" xmlns="http://www.w3.org/2000/svg"><circle cx="12" cy="12" r="12"/><path d="M16.5 8.5L10.5 14.5L7.5 11.5" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'''
            col = "#0F172A"
        else:
            icon = '''<svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="12" cy="12" r="11" stroke="#D1D5DB" stroke-width="2"/></svg>'''
            col = "#9CA3AF"
        line = '<div style="width:60px;height:1px;background:#E5E7EB;margin:0 12px;"></div>' if i < 2 else ''
        items += f'<div style="display:flex;align-items:center;">{icon}<span style="font-size:13px;font-weight:700;color:{col};margin-left:8px;font-family:Inter,sans-serif;">{label}</span>{line}</div>'
    return f'<div style="display:flex;align-items:center;justify-content:center;padding:24px 0 12px;background:transparent;">{items}</div>'


def make_status_html(msg: str, step: int = 0) -> str:
    prog = make_progress_html(step)
    if not msg:
        return prog
    return prog + f'<div style="text-align:center;padding:4px 0 8px;font-size:13px;color:#FF5A1F;font-weight:600;font-family:Inter,sans-serif;">{msg}</div>'


HERO_HTML = """
<div style="display: flex; flex-direction: column; align-items: center; justify-content: center; width: 100%; min-height: 40vh; text-align: center; font-family:'Inter',sans-serif; background:transparent;">
  <div style="display:inline-flex;align-items:center;padding:6px 16px;background:#FFF4ED;
    border-radius:999px;font-size:11px;font-weight:700;
    letter-spacing:0.1em;text-transform:uppercase;color:#FF5A1F;margin-bottom:24px;">
    Intelligent Trip Design
  </div>
  <div style="font-family:'Syne',sans-serif;font-size:52px;font-weight:800;
    color:#6687ba;letter-spacing:-1px;line-height:1.15;margin-bottom:20px;">
    Where would you<br>
    <span style="color:#FF5A1F;text-decoration:underline;text-decoration-thickness: 4px;
      text-decoration-color:#FFD7C2;text-underline-offset:6px;">like to wander?</span>
  </div>
  <p style="color:#6B7280;font-size:17px;line-height:1.6;max-width:500px;margin:0 auto;font-weight:400;">
    Your high-end travel concierge powered by real-time budget data and global place discovery.
  </p>
</div>
"""

WELCOME_MSG = HERO_HTML


# ── AI-powered extraction (replaces fragile regex) ────────────────────────
async def extract_trip_details(user_message: str) -> dict:
    """Use OpenAI GPT-4o-mini to reliably extract destination, days, travelers, style."""
    prompt = f"""Extract trip planning details from this message. Return ONLY valid JSON, nothing else.

Message: "{user_message}"

Return this exact JSON structure:
{{
  "destination": "city name only, e.g. Tirupati or Coorg",
  "days": 3,
  "travelers": 1,
  "style": "budget or moderate or luxury",
  "is_correction": false
}}

Rules:
- destination: ONLY the real place name. Never return words like 'budget', 'trip', 'days', 'than', 'for', 'plan', 'want'
- If the message says "not X, I mean Y" or "not X, asking for Y" then destination = Y
- If two destinations mentioned (e.g. "Tirupati then Coorg"), pick the FIRST one
- If unclear or no destination found, destination = "Paris"
- days: number of days as integer (default 3, "week" = 7, "weekend" = 2)
- travelers: number of people as integer (default 1, "couple" = 2, number before "friends" = that number)
- style: "budget" if cheap/affordable/low cost mentioned, "luxury" if premium/5star/high end, else "moderate"
- is_correction: true if user is clearly correcting a previous wrong answer"""

    try:
        async with httpx.AsyncClient(timeout=12) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-4o-mini",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0,
                    "max_tokens": 150
                }
            )
            data = resp.json()
            text = data["choices"][0]["message"]["content"].strip()
            text = re.sub(r"```json|```", "", text).strip()
            return json.loads(text)
    except Exception as e:
        print(f"  ⚠️  AI extraction error: {e} — using fallback")
        return {
            "destination": "Paris",
            "days": 3,
            "travelers": 1,
            "style": "moderate",
            "is_correction": False
        }


async def run_full_pipeline(destination, days, travelers, style, progress_fn=None):
    from agents import Runner
    from trip_agents.places_agent import places_agent
    from trip_agents.budget_agent import budget_agent
    from trip_agents.itinerary_agent import itinerary_agent
    from trip_agents.orchestrator import trip_planner_agent

    def upd(msg, step=0):
        if progress_fn: progress_fn(msg, step)

    upd(f"📍 Finding attractions in {destination}...", 1)
    p = await Runner.run(places_agent, input=f"Get top places in {destination}. category='all'.")
    places_out = p.final_output

    upd("💰 Fetching live costs + exchange rate...", 2)
    b = await Runner.run(budget_agent, input=f"Estimate budget: {destination}, {days} days, {travelers} travelers, {style}.")
    budget_out = b.final_output

    upd("🗓️ Building itinerary...", 3)
    daily = 100.0
    try:
        match = re.search(r"\$([\d.]+)\s*per\s*person.{0,15}?day", budget_out, re.IGNORECASE)
        if not match:
            match = re.search(r"daily.{0,30}?\$\s*([\d.]+)", budget_out, re.IGNORECASE)
        if match:
            daily = float(match.group(1))
    except:
        pass

    it = await Runner.run(
        itinerary_agent,
        input=f"Create {days}-day itinerary for {destination}. Travelers:{travelers}|Style:{style}|Daily budget USD:{daily}\nPlaces:{places_out}"
    )
    itin_out = it.final_output

    upd("✨ Formatting your plan...", 3)
    final = await Runner.run(
        trip_planner_agent,
        input=f"Combine into complete travel plan.\nTRIP:{destination}|{days}d|{travelers}pax|{style}\nPLACES:{places_out}\nBUDGET:{budget_out}\nITINERARY:{itin_out}"
    )
    upd("✅ Your plan is ready!", 3)
    return final.final_output


def chat(user_message: str, history: list):
    if not user_message.strip():
        yield history, make_status_html("", 0), ""
        return

    history = history + [{"role": "user", "content": user_message}]
    yield history, make_status_html("🧠 Understanding your request...", 0), ""

    # ── AI-powered extraction ─────────────────────────────────────
    _loop = asyncio.new_event_loop()
    try:
        trip = _loop.run_until_complete(extract_trip_details(user_message))
    finally:
        _loop.close()

    destination = trip.get("destination", "Paris").strip().title()
    days        = int(trip.get("days", 3))
    travelers   = int(trip.get("travelers", 1))
    style       = trip.get("style", "moderate")
    print(f"  → Extracted: {destination} | {days}d | {travelers} people | {style}")

    status_holder = {"msg": "", "step": 0}
    result_holder = {"output": None, "error": None}

    def on_progress(msg, step=0):
        status_holder["msg"] = msg
        status_holder["step"] = step

    def run_thread():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result_holder["output"] = loop.run_until_complete(
                run_full_pipeline(destination, days, travelers, style, on_progress)
            )
        except Exception as e:
            result_holder["error"] = str(e)
        finally:
            loop.close()

    t = threading.Thread(target=run_thread)
    t.start()

    import time
    while t.is_alive():
        yield history, make_status_html(
            status_holder["msg"] or "Agents working...",
            status_holder["step"]
        ), ""
        time.sleep(1.2)
    t.join()

    resp = (
        f"⚠️ Error: {result_holder['error']}\n\nCheck API keys and try again."
        if result_holder["error"] else result_holder["output"]
    )
    history = history + [{"role": "assistant", "content": resp}]
    yield history, make_status_html("✅ Plan ready — ask a follow-up or pick a new destination.", 3), ""


def clear_chat():
    return ([{"role": "assistant", "content": WELCOME_MSG}], make_progress_html(0), "")


DESTINATIONS = [
    ("🏰  Paris, France",   "Plan a 5-day romantic trip to Paris for a couple, moderate budget"),
    ("⛩️  Tokyo, Japan",    "7-day luxury Tokyo exploration for a solo traveler"),
    ("🏔️  Manali, India",   "4-day Manali budget trip for a group of 5 friends"),
    ("🏝️  Bali, Indonesia", "6-day Bali wellness and beach trip, moderate budget"),
    ("🕌  Jaipur, India",   "3-day Jaipur trip for a couple, moderate"),
    ("🗽  New York, USA",   "5 days in New York for 3 people, moderate"),
    ("🌴  Goa, India",      "3-day Goa trip for 4 friends, budget"),
    ("🏖️  Andaman, India",  "5 days Andaman for 2, moderate budget"),
]

REFINEMENTS = [
    ("💸", "Make it cheaper"),
    ("📅", "Add 2 more days"),
    ("🍜", "Focus on local food"),
    ("✨", "Upgrade to luxury"),
]


def build_app():
    with gr.Blocks(title="Concierge — AI Travel Planner", css=CUSTOM_CSS) as app:

        gr.HTML(HEADER_HTML)

        with gr.Row(elem_id="app-body"):

            # ── Sidebar ──────────────────────────────────────────────
            with gr.Column(scale=1, min_width=260, elem_id="sidebar"):
                gr.HTML('<span class="sidebar-label">Destinations</span>')
                dest_btns = []
                for label, prompt in DESTINATIONS:
                    btn = gr.Button(label, elem_classes=["dest-btn"])
                    dest_btns.append((btn, prompt))

                gr.HTML('<div id="sidebar-bottom"><span class="sidebar-label">Refinements</span>')
                refine_btns = []
                for icon, text in REFINEMENTS:
                    rb = gr.Button(f'{icon}  "{text}"', elem_classes=["refine-btn"])
                    refine_btns.append((rb, text))
                gr.HTML('</div>')

            # ── Main ─────────────────────────────────────────────────
            with gr.Column(scale=4, elem_id="main-col"):

                status_box = gr.HTML(value=make_progress_html(0))

                chatbot = gr.Chatbot(
                    value=[{"role": "assistant", "content": WELCOME_MSG}],
                    elem_id="chatbot",
                    show_label=False,
                )

                with gr.Column(elem_id="input-container"):
                    with gr.Row(elem_id="input-box"):
                        msg_input = gr.Textbox(
                            placeholder="Where to? (e.g., '3 days in Udaipur for a couple')",
                            show_label=False,
                            elem_id="msg-input",
                            scale=5,
                            lines=1,
                            max_lines=4,
                        )
                        send_btn = gr.Button("PLAN TRIP", elem_id="send-btn", scale=1)

                    gr.HTML('<div id="hint-bar">SHIFT+ENTER FOR NEWLINE · POWERED BY ME AND MY BRAIN</div>')

        # ── Wiring ───────────────────────────────────────────────────
        def handle(message, history):
            for h, s, m in chat(message, history):
                yield h, s, m

        send_btn.click(handle, [msg_input, chatbot], [chatbot, status_box, msg_input])
        msg_input.submit(handle, [msg_input, chatbot], [chatbot, status_box, msg_input])

        for btn, prompt in dest_btns:
            btn.click(fn=lambda p=prompt: p, outputs=msg_input)
        for rb, text in refine_btns:
            rb.click(fn=lambda t=text: t, outputs=msg_input)

    return app


if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        print("❌  OPENAI_API_KEY missing")
        exit(1)
    print("🚀  Launching Concierge — AI Travel Planner...")
    app = build_app()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        show_error=True,
        share=False,
    )