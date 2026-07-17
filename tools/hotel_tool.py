"""
tools/hotel_tool.py
-------------------
Uses Firecrawl's native /v1/search endpoint to find hotel information.
geopy/Nominatim is used to get precise coordinates for the area.
"""

import os
import logging
import requests
import re
import html as _html
from geopy.geocoders import Nominatim

logger = logging.getLogger(__name__)

# Upgraded to the Search endpoint
FIRECRAWL_URL = "https://api.firecrawl.dev/v1/search"


# ── Helper: get coordinates ───────────────────────────────────────────────────

def get_coordinates(city: str) -> tuple[float, float] | None:
    """Return (lat, lon) for a city using geopy + Nominatim."""
    geolocator = Nominatim(user_agent="TinaTravelBot/2.0")
    try:
        location = geolocator.geocode(city, timeout=10)
        if location:
            return (location.latitude, location.longitude)
    except Exception:
        pass
    return None


# ── Main entry point used by Hotel Researcher agent ──────────────────────────

def research_hotels(city: str, budget: str = "any") -> dict:
    """
    Full pipeline: get coords + search the web for hotels via Firecrawl.
    Returns structured hotel search results.
    """
    coords = get_coordinates(city)

    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        logger.warning("FIRECRAWL_API_KEY not set — hotel search unavailable.")
        return {"success": False, "error": "FIRECRAWL_API_KEY not set — hotel search unavailable."}

    budget_query = {
        "budget": "cheap budget hotels under 1500 rupees",
        "mid-range": "best mid-range hotels 2000 to 5000 rupees",
        "luxury": "luxury 5-star hotels",
    }.get(budget.lower(), "best hotels")

    query = f"{budget_query} in {city} with reviews and prices"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "query": query,
        "limit": 5,
        "scrapeOptions": {
            "formats": ["markdown"],
            "onlyMainContent": True
        }
    }

    try:
        resp = requests.post(FIRECRAWL_URL, json=payload, headers=headers, timeout=45)
        data = resp.json()

        if data.get("success") and data.get("data"):
            # Helper: remove markdown noise and keep a short text preview
            def _strip_markdown_images(md: str) -> str:
                return re.sub(r'!\[.*?\]\([^)]*\)', '', md or '')

            def _strip_links(md: str) -> str:
                return re.sub(r'\[([^]]+)\]\([^)]*\)', r'\1', md or '')

            def _strip_html_tags(s: str) -> str:
                return re.sub(r'<[^>]+>', '', s or '')

            def _clean_text(md: str) -> str:
                t = _strip_markdown_images(md)
                t = _strip_links(t)
                t = _strip_html_tags(t)
                t = _html.unescape(t)
                t = re.sub(r'\s+', ' ', t).strip()
                return t

            results = []

            for item in data.get("data", []):
                raw_md = item.get("markdown", "") or ""
                clean = _clean_text(raw_md)
                preview = clean[:800]

                results.append({
                    "title": item.get("metadata", {}).get("title", ""),
                    "url": item.get("url"),
                    "summary": preview,
                })

            return {
                "success": True,
                "city": city,
                "coordinates": coords,
                "results": results,
            }
        else:
            return {"success": False, "error": f"No hotel data found for {city}. Try adjusting the search parameters."}

    except Exception as e:
        return {"success": False, "error": f"Hotel search failed: {str(e)}"}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    print(research_hotels("vizag", "mid-range"))