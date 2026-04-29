import os
import httpx
from dotenv import load_dotenv

load_dotenv()

OPENTRIPMAP_KEY = os.getenv("OPENTRIPMAP_KEY")
TAVILY_KEY      = os.getenv("TAVILY_API_KEY")
OPENAI_KEY      = os.getenv("OPENAI_API_KEY")

print("\n" + "═"*55)
print("  API HEALTH CHECK — AI Trip Planner")
print("═"*55)


# ── TEST 1: OpenTripMap ───────────────────────────────────────
print("\n📍 TEST 1: OpenTripMap (Places API)")
print("─"*55)
try:
    with httpx.Client(timeout=10) as client:
        # Step 1: Geocode
        geo = client.get(
            "https://api.opentripmap.com/0.1/en/places/geoname",
            params={"name": "Goa", "apikey": OPENTRIPMAP_KEY}
        ).json()

        if "lat" not in geo:
            print("  ❌ Geocoding failed — check OPENTRIPMAP_KEY")
        else:
            print(f"  ✅ Geocoded 'Goa' → lat={geo['lat']}, lon={geo['lon']}, country={geo.get('country')}")

            # Step 2: Fetch places
            places = client.get(
                "https://api.opentripmap.com/0.1/en/places/radius",
                params={
                    "radius": 10000,
                    "lon": geo["lon"],
                    "lat": geo["lat"],
                    "kinds": "interesting_places",
                    "limit": 5,
                    "rate": 2,
                    "format": "json",
                    "apikey": OPENTRIPMAP_KEY,
                }
            ).json()

            if isinstance(places, list) and len(places) > 0:
                print(f"  ✅ Found {len(places)} places. Top results:")
                for p in places[:3]:
                    print(f"     • {p.get('name', 'Unnamed')} [{p.get('kinds','').split(',')[0]}]")
            else:
                print("  ⚠️  API responded but returned no places. Key may have quota issues.")

except Exception as e:
    print(f"  ❌ OpenTripMap error: {e}")


# ── TEST 2: Tavily (Budget web search) ────────────────────────
print("\n💰 TEST 2: Tavily (Live Budget Search)")
print("─"*55)
try:
    from tavily import TavilyClient
    client = TavilyClient(api_key=TAVILY_KEY)

    result = client.search(
        query="average budget hotel cost per night Goa India 2025 USD",
        search_depth="basic",
        max_results=3,
        include_answer=True,
    )

    answer = result.get("answer", "")
    sources = result.get("results", [])

    if answer:
        print(f"  ✅ Tavily AI answer: {answer[:200]}")
    else:
        print("  ⚠️  No AI answer returned")

    if sources:
        print(f"  ✅ Found {len(sources)} web sources. Top source:")
        print(f"     • {sources[0].get('title','')[:60]}")
        print(f"       {sources[0].get('url','')[:60]}")
    else:
        print("  ⚠️  No sources returned")

except Exception as e:
    print(f"  ❌ Tavily error: {e}")


# ── TEST 3: Exchange Rate API ─────────────────────────────────
print("\n💱 TEST 3: Exchange Rate API (USD → INR, no key needed)")
print("─"*55)
try:
    resp = httpx.get("https://open.er-api.com/v6/latest/USD", timeout=6)
    data = resp.json()
    inr  = data.get("rates", {}).get("INR")
    eur  = data.get("rates", {}).get("EUR")
    if inr:
        print(f"  ✅ Live rates fetched successfully")
        print(f"     • 1 USD = ₹{inr}")
        print(f"     • 1 USD = €{eur}")
        print(f"     • Last updated: {data.get('time_last_update_utc','')[:25]}")
    else:
        print("  ⚠️  Rates fetched but INR not found")
except Exception as e:
    print(f"  ❌ Exchange rate API error: {e}")


# ── TEST 4: OpenAI ────────────────────────────────────────────
print("\n🤖 TEST 4: OpenAI API (Agents SDK)")
print("─"*55)
try:
    import asyncio
    from agents import Agent, Runner

    test_agent = Agent(
        name="test_agent",
        instructions="You are a test agent. Reply with exactly: 'OpenAI connection successful.'"
    )

    async def ping():
        result = await Runner.run(test_agent, input="ping")
        return result.final_output

    response = asyncio.run(ping())
    print(f"  ✅ OpenAI responded: {response.strip()}")

except Exception as e:
    print(f"  ❌ OpenAI error: {e}")


# ── SUMMARY ───────────────────────────────────────────────────
print("\n" + "═"*55)
print("  Done. Fix any ❌ before running the full app.")
print("═"*55 + "\n")