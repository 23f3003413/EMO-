import httpx
import os
import json
import re
from agents import function_tool
from tavily import TavilyClient

TAVILY_KEY = os.getenv("TAVILY_API_KEY")


def get_live_exchange_rate(to_currency: str = "INR") -> float:
    """Fetch live USD exchange rate — completely free, no key needed."""
    try:
        resp = httpx.get(
            "https://open.er-api.com/v6/latest/USD",
            timeout=6
        )
        data = resp.json()
        rate = data.get("rates", {}).get(to_currency)
        if rate:
            return float(rate)
    except Exception:
        pass
    # Fallback values if API is unreachable
    fallbacks = {"INR": 83.5, "EUR": 0.92, "GBP": 0.79, "JPY": 149.0}
    return fallbacks.get(to_currency, 1.0)


def parse_usd_amount(text: str) -> float | None:
    """
    Extract a daily USD dollar figure from search result text.
    Handles patterns like: $50/day, $40-80 per day, 60 USD daily, etc.
    """
    if not text:
        return None

    patterns = [
        r"\$\s*(\d+)\s*[-–to]+\s*\$?\s*(\d+)\s*(?:per\s*day|/day|daily|a\s*day)",
        r"\$\s*(\d+)\s*(?:per\s*day|/day|daily|a\s*day)",
        r"(\d+)\s*[-–]\s*(\d+)\s*(?:USD|US\$|dollars?)\s*(?:per\s*day|/day|daily)",
        r"(\d+)\s*(?:USD|US\$|dollars?)\s*(?:per\s*day|/day|daily|a\s*day)",
    ]

    for pat in patterns:
        match = re.search(pat, text, re.IGNORECASE)
        if match:
            nums = [float(x) for x in match.groups() if x is not None]
            if nums:
                return round(sum(nums) / len(nums), 2)
    return None


# Sensible fallback daily costs (USD) when search finds nothing parseable
FALLBACK_COSTS = {
    "accommodation": {"budget": 20,  "moderate": 80,  "luxury": 250},
    "food":          {"budget": 10,  "moderate": 30,  "luxury": 80},
    "transport":     {"budget": 5,   "moderate": 15,  "luxury": 40},
    "activities":    {"budget": 8,   "moderate": 20,  "luxury": 60},
}


@function_tool
def estimate_budget(destination: str, days: int, travelers: int = 1, style: str = "moderate") -> str:
    """
    Estimate a real, current travel budget using live web search for up-to-date costs.
    Converts to INR using live exchange rate.

    Args:
        destination: Any city or country in the world
        days: Number of travel days (must be > 0)
        travelers: Number of people traveling (default 1)
        style: Travel style — 'budget', 'moderate', or 'luxury'

    Returns:
        JSON string with realistic, live-sourced budget breakdown in both USD and INR.
    """
    if not TAVILY_KEY:
        return json.dumps({"error": "TAVILY_API_KEY not set in .env file"})

    if days <= 0:
        return json.dumps({"error": "days must be greater than 0"})

    style = style.lower()
    if style not in ["budget", "moderate", "luxury"]:
        style = "moderate"

    tavily = TavilyClient(api_key=TAVILY_KEY)

    search_queries = {
        "accommodation": f"average {style} hotel price per night {destination} 2025 USD",
        "food":          f"average daily food cost {destination} 2025 tourist USD per day",
        "transport":     f"local transport cost per day {destination} 2025 tourist USD",
        "activities":    f"average tourist activities cost per day {destination} 2025 USD",
    }

    costs_usd = {}
    search_sources = {}

    for category, query in search_queries.items():
        found_cost = None
        source_url = ""

        try:
            results = tavily.search(
                query=query,
                search_depth="basic",
                max_results=5,
                include_answer=True,
            )

            # Try the AI-synthesized answer first
            answer = results.get("answer", "")
            found_cost = parse_usd_amount(answer)

            # If answer didn't yield a number, scan each result's content
            if not found_cost:
                for result in results.get("results", []):
                    content = result.get("content", "")
                    found_cost = parse_usd_amount(content)
                    if found_cost:
                        source_url = result.get("url", "")
                        break

        except Exception:
            pass  # falls through to fallback below

        if found_cost:
            costs_usd[category] = found_cost
            search_sources[category] = source_url or "web search"
        else:
            costs_usd[category] = FALLBACK_COSTS[category][style]
            search_sources[category] = "estimated (fallback)"

    # Calculate totals
    daily_per_person   = round(sum(costs_usd.values()), 2)
    total_usd          = round(daily_per_person * days * travelers, 2)

    inr_rate  = get_live_exchange_rate("INR")
    total_inr = int(round(total_usd * inr_rate))

    return json.dumps({
        "destination":              destination,
        "days":                     days,
        "travelers":                travelers,
        "style":                    style,
        "data_source":              "Tavily live web search + open.er-api.com exchange rates",
        "live_usd_to_inr_rate":     inr_rate,
        "daily_breakdown_per_person_usd": costs_usd,
        "daily_total_per_person_usd":     daily_per_person,
        "total_trip_usd":                 total_usd,
        "total_trip_inr":                 total_inr,
        "sources":                        search_sources,
        "disclaimer": "Costs are estimates based on live web data. Prices vary by season and availability.",
    }, indent=2)