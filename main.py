import os
import re
import asyncio
import json
import httpx
from dotenv import load_dotenv

load_dotenv()


def check_env():
    missing = []
    for key in ["OPENAI_API_KEY", "OPENTRIPMAP_KEY", "TAVILY_API_KEY"]:
        if not os.getenv(key):
            missing.append(key)
    if missing:
        print(f"\n❌  Missing API keys in .env: {', '.join(missing)}")
        return False
    print("✅  All API keys found.\n")
    return True


async def extract_trip_details(user_message: str) -> dict:
    """Use OpenAI GPT to reliably extract trip details from any natural language input."""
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
- travelers: number of people as integer (default 1, "couple" = 2, "friends" uses the number before it)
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
            # Strip markdown code fences if present
            text = re.sub(r"```json|```", "", text).strip()
            result = json.loads(text)
            return result
    except Exception as e:
        print(f"  ⚠️  Extraction error: {e} — using fallback")
        return {
            "destination": "Paris",
            "days": 3,
            "travelers": 1,
            "style": "moderate",
            "is_correction": False
        }


async def run_full_pipeline(destination: str, days: int, travelers: int, style: str) -> str:
    """
    Explicitly runs all 3 agents in sequence — guaranteed execution.
    Returns the final formatted travel plan.
    """
    from agents import Runner
    from trip_agents.places_agent import places_agent
    from trip_agents.budget_agent import budget_agent
    from trip_agents.itinerary_agent import itinerary_agent
    from trip_agents.orchestrator import trip_planner_agent

    # ── STEP 1: Places Agent ─────────────────────────────────────────
    print("  [1/4] 📍 Places Agent running...")
    places_result = await Runner.run(
        places_agent,
        input=f"Get top places to visit in {destination}. Use category='all'.",
    )
    places_output = places_result.final_output
    print("  [1/4] ✅ Places Agent done.\n")

    # ── STEP 2: Budget Agent ─────────────────────────────────────────
    print("  [2/4] 💰 Budget Agent running...")
    budget_result = await Runner.run(
        budget_agent,
        input=f"Estimate budget for {destination}, {days} days, {travelers} travelers, {style} style.",
    )
    budget_output = budget_result.final_output
    print("  [2/4] ✅ Budget Agent done.\n")

    # ── STEP 3: Itinerary Agent ──────────────────────────────────────
    print("  [3/4] 🗓️  Itinerary Agent running...")
    daily_budget = 100.0
    try:
        match = re.search(r"daily.{0,30}?\$\s*([\d.]+)", budget_output, re.IGNORECASE)
        if not match:
            match = re.search(r"\$([\d.]+).{0,20}?per.{0,10}?day", budget_output, re.IGNORECASE)
        if match:
            daily_budget = float(match.group(1))
    except Exception:
        pass

    itinerary_result = await Runner.run(
        itinerary_agent,
        input=f"""Create a {days}-day itinerary for {destination}.
Travelers: {travelers}
Style: {style}
Daily budget per person (USD): {daily_budget}
Places data: {places_output}
""",
    )
    itinerary_output = itinerary_result.final_output
    print("  [3/4] ✅ Itinerary Agent done.\n")

    # ── STEP 4: Orchestrator formats everything ──────────────────────
    print("  [4/4] ✈️  Formatting final plan...")
    final_result = await Runner.run(
        trip_planner_agent,
        input=f"""Combine this data into a complete travel plan.

=== TRIP DETAILS ===
Destination: {destination}
Days: {days}
Travelers: {travelers}
Style: {style}

=== PLACES DATA ===
{places_output}

=== BUDGET DATA ===
{budget_output}

=== ITINERARY DATA ===
{itinerary_output}
""",
    )
    print("  [4/4] ✅ Done!\n")
    return final_result.final_output


async def chat_loop():
    from memory.store import TripMemory
    memory = TripMemory()

    print("🌍  AI Trip Planner — Terminal Mode")
    print("Type your trip request. Type 'quit' to exit.\n")
    print("─" * 60)

    while True:
        user_input = input("\n🧑 You: ").strip()

        if user_input.lower() in ["quit", "exit", "q"]:
            print("👋  Goodbye!")
            break
        if not user_input:
            continue

        memory.add_user_message(user_input)
        print("\n🤖 Running full agent pipeline...\n")

        try:
            # ── AI-powered extraction (replaces fragile regex) ───────
            print("  [0/4] 🧠 Extracting trip details with AI...")
            trip = await extract_trip_details(user_input)

            destination = trip.get("destination", "Paris").strip().title()
            days        = int(trip.get("days", 3))
            travelers   = int(trip.get("travelers", 1))
            style       = trip.get("style", "moderate")
            correction  = trip.get("is_correction", False)

            print(f"  [0/4] ✅ Extracted → Destination: {destination} | Days: {days} | Travelers: {travelers} | Style: {style}")
            if correction:
                print("         (Correction detected — using updated destination)")
            print()

            response = await run_full_pipeline(destination, days, travelers, style)
            memory.add_assistant_message(response)

            print("─" * 60)
            print(response)
            print("─" * 60)

        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")


if __name__ == "__main__":
    if not check_env():
        exit(1)
    asyncio.run(chat_loop())