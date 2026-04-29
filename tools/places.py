import httpx
import os
import json
from agents import function_tool

OPENTRIPMAP_KEY = os.getenv("OPENTRIPMAP_KEY")

CATEGORY_MAP = {
    "landmark":   "historic,cultural",
    "food":       "foods",
    "nature":     "natural",
    "museum":     "museums",
    "experience": "amusements",
    "beach":      "beaches",
    "all":        "interesting_places",
}


@function_tool
def get_places(destination: str, category: str = "all") -> str:
    """
    Fetch real, live top tourist places for any destination worldwide using OpenTripMap API.

    Args:
        destination: Any city in the world — Paris, Jaipur, Seoul, Cape Town, etc.
        category: Filter type — 'landmark', 'food', 'nature', 'museum', 'experience', 'beach', or 'all'

    Returns:
        JSON string with live places data including names, types, ratings, and descriptions.
    """
    if not OPENTRIPMAP_KEY:
        return json.dumps({"error": "OPENTRIPMAP_KEY not set in .env file"})

    kind = CATEGORY_MAP.get(category.lower(), "interesting_places")

    try:
        with httpx.Client(timeout=12) as client:

            # --- Step 1: Geocode the destination ---
            geo_resp = client.get(
                "https://api.opentripmap.com/0.1/en/places/geoname",
                params={"name": destination, "apikey": OPENTRIPMAP_KEY}
            )
            geo_resp.raise_for_status()
            geo = geo_resp.json()

            if "lat" not in geo:
                return json.dumps({
                    "error": f"Could not geocode destination: {destination}",
                    "tip": "Try a more specific city name"
                })

            lat = geo["lat"]
            lon = geo["lon"]
            country = geo.get("country", "")

            # --- Step 2: Fetch nearby top-rated places ---
            radius_resp = client.get(
                "https://api.opentripmap.com/0.1/en/places/radius",
                params={
                    "radius":  15000,       # 15km radius
                    "lon":     lon,
                    "lat":     lat,
                    "kinds":   kind,
                    "limit":   10,
                    "rate":    2,           # rating >= 2 out of 3 (good filter)
                    "format":  "json",
                    "apikey":  OPENTRIPMAP_KEY,
                }
            )
            radius_resp.raise_for_status()
            features = radius_resp.json()

            if not features:
                return json.dumps({
                    "destination": destination,
                    "note": "No results found for this category. Try category='all'",
                    "places": []
                })

            # --- Step 3: Enrich top 6 places with details ---
            places = []
            for item in features[:6]:
                xid  = item.get("xid", "")
                name = item.get("name", "").strip()

                if not name or not xid:
                    continue

                description = f"Notable attraction in {destination}"
                try:
                    detail_resp = client.get(
                        f"https://api.opentripmap.com/0.1/en/places/xid/{xid}",
                        params={"apikey": OPENTRIPMAP_KEY},
                        timeout=6
                    )
                    detail = detail_resp.json()
                    info = detail.get("info", {})
                    if info and info.get("descr"):
                        description = info["descr"][:250].strip()
                except Exception:
                    pass  # description stays as default

                raw_rate = item.get("rate", 2)
                normalized_rating = round((raw_rate / 3) * 5, 1)

                places.append({
                    "name":        name,
                    "type":        item.get("kinds", "attraction").split(",")[0].replace("_", " "),
                    "rating":      normalized_rating,
                    "description": description,
                    "coordinates": {
                        "lat": item.get("point", {}).get("lat"),
                        "lon": item.get("point", {}).get("lon"),
                    }
                })

        return json.dumps({
            "destination":  destination,
            "country":      country,
            "source":       "OpenTripMap API (live data)",
            "category":     category,
            "total_found":  len(places),
            "places":       places,
        }, indent=2)

    except httpx.TimeoutException:
        return json.dumps({"error": "Request timed out — OpenTripMap may be slow. Try again."})
    except httpx.HTTPStatusError as e:
        return json.dumps({"error": f"HTTP error {e.response.status_code}: {str(e)}"})
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"})