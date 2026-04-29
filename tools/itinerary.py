import json
from agents import function_tool
from datetime import date, timedelta


TIME_SLOTS = {
    "morning":   "9:00 AM – 12:30 PM",
    "afternoon": "1:30 PM – 5:30 PM",
    "evening":   "6:30 PM – 9:30 PM",
}


@function_tool
def generate_itinerary(
    destination: str,
    days: int,
    places_json: str,
    daily_budget_usd: float,
    travelers: int = 1,
    style: str = "moderate"
) -> str:
    """
    Generate a structured day-by-day travel itinerary from places and budget data.

    Args:
        destination: Target city or country
        days: Number of travel days
        places_json: JSON string of places (output from get_places tool)
        daily_budget_usd: Daily budget per person in USD (from estimate_budget tool)
        travelers: Number of travelers
        style: Travel style — 'budget', 'moderate', or 'luxury'

    Returns:
        JSON string with complete day-by-day itinerary including tips and packing suggestions.
    """
    # Parse places data
    try:
        places_data = json.loads(places_json)
        places = places_data.get("places", [])
    except (json.JSONDecodeError, TypeError):
        places = []

    start_date = date.today() + timedelta(days=7)
    itinerary  = []

    for day_num in range(1, days + 1):
        current_date = start_date + timedelta(days=day_num - 1)

        # Assign 2 places per day, cycling if there are fewer places than needed
        idx_morning   = ((day_num - 1) * 2)     % max(len(places), 1)
        idx_afternoon = ((day_num - 1) * 2 + 1) % max(len(places), 1)

        morning_place   = places[idx_morning]["name"]   if places else "City exploration"
        afternoon_place = places[idx_afternoon]["name"] if places and idx_afternoon != idx_morning else "Local neighbourhood walk"

        # Day theme based on day number and style
        themes = {
            1: f"Arrival & first impressions of {destination}",
            2: f"Deep dive into {destination}'s culture",
            3: f"Hidden gems & local experiences",
            4: f"Day trip or adventure day",
            5: f"Leisure & shopping day",
        }
        theme = themes.get(day_num, f"Day {day_num} in {destination}")

        # Meal suggestions based on style
        if style == "budget":
            meals = ["Breakfast: Street food or hostel kitchen (~$3)", f"Lunch: Local canteen near {morning_place} (~$5)", "Dinner: Night market or food stall (~$7)"]
        elif style == "luxury":
            meals = ["Breakfast: Hotel buffet or upscale café (~$20)", f"Lunch: Rooftop restaurant near {morning_place} (~$40)", "Dinner: Fine dining experience (~$80)"]
        else:
            meals = ["Breakfast: Local café or guesthouse (~$8)", f"Lunch: Mid-range restaurant near {morning_place} (~$15)", "Dinner: Recommended local restaurant (~$20)"]

        day_plan = {
            "day":   day_num,
            "date":  current_date.strftime("%A, %d %B %Y"),
            "theme": theme,
            "schedule": {
                "morning":   f"{morning_place} ({TIME_SLOTS['morning']})",
                "afternoon": f"{afternoon_place} ({TIME_SLOTS['afternoon']})",
                "evening":   f"Dinner + evening walk ({TIME_SLOTS['evening']})",
            },
            "meals": meals,
            "estimated_spend_usd": round(daily_budget_usd, 2),
            "day_tip": _get_day_tip(day_num, destination),
        }
        itinerary.append(day_plan)

    return json.dumps({
        "destination":  destination,
        "total_days":   days,
        "travelers":    travelers,
        "style":        style,
        "trip_start":   start_date.strftime("%d %B %Y"),
        "trip_end":     (start_date + timedelta(days=days - 1)).strftime("%d %B %Y"),
        "itinerary":    itinerary,
        "packing_tips": [
            "Pack light — one carry-on saves time and fees",
            "Download offline maps (Google Maps or Maps.me)",
            "Keep digital + physical copies of all documents",
            f"Learn 5 basic phrases in the local language",
            "Carry a reusable water bottle",
        ],
        "general_tips": [
            "Inform your bank about travel dates to avoid card blocks",
            "Buy local SIM on arrival for cheaper data",
            "Book must-see attractions in advance online to skip queues",
            f"Check visa requirements for {destination} before travel",
        ]
    }, indent=2)


def _get_day_tip(day_num: int, destination: str) -> str:
    tips = [
        f"Day 1 tip: Don't overplan — let {destination} surprise you on arrival.",
        f"Day 2 tip: Visit the most popular spot early morning to beat the crowds.",
        f"Day 3 tip: Ask your hotel/hostel staff for their personal favourite hidden spots.",
        f"Day 4 tip: Try one thing that scares you slightly — best travel memories come from it.",
        f"Day 5 tip: Save one attraction for last — it gives you a reason to return.",
    ]
    return tips[(day_num - 1) % len(tips)]