"""
maps_scraper.py — Search Google Maps via SerpAPI and return structured business data.
"""

import os
import time
from serpapi import GoogleSearch
from config import SERPAPI_KEY, CATEGORIES, LOCATIONS, SERP_REQUEST_DELAY


def _get_api_key() -> str:
    """Return the SerpAPI key from config or environment variable."""
    key = SERPAPI_KEY or os.environ.get("SERPAPI_KEY", "")
    if not key:
        raise RuntimeError(
            "No SerpAPI key found. Set SERPAPI_KEY in config.py or as an env var."
        )
    return key


def search_google_maps(category: str, location: dict, api_key: str) -> list[dict]:
    """
    Run a single Google Maps search via SerpAPI.

    Args:
        category:  e.g. "physical therapy"
        location:  dict with "query" (e.g. "Honolulu, HI") and "island"
        api_key:   SerpAPI key

    Returns:
        List of dicts with keys: name, category, address, phone, website, island
    """
    query = f"{category} in {location['query']}"
    print(f"  [>>]  Searching: {query}")

    params = {
        "engine": "google_maps",
        "q": query,
        "type": "search",
        "api_key": api_key,
    }

    search = GoogleSearch(params)
    results = search.get_dict()

    leads = []
    for place in results.get("local_results", []):
        lead = {
            "Business Name": place.get("title", ""),
            "Category": category,
            "Address": place.get("address", ""),
            "Phone": place.get("phone", ""),
            "Website": place.get("website", ""),
            "Email": "",  # filled later by email scraper
            "Island": location["island"],
        }
        leads.append(lead)

    print(f"        -> Found {len(leads)} results")
    return leads


def scrape_all_maps_leads() -> list[dict]:
    """
    Iterate over every category × location combination and collect leads.

    Returns:
        Combined list of all lead dicts.
    """
    api_key = _get_api_key()
    all_leads: list[dict] = []
    seen = set()  # deduplicate by (name, address)

    total_searches = len(CATEGORIES) * len(LOCATIONS)
    current = 0

    for category in CATEGORIES:
        for location in LOCATIONS:
            current += 1
            print(f"\n[{current}/{total_searches}]")
            try:
                leads = search_google_maps(category, location, api_key)
                for lead in leads:
                    key = (lead["Business Name"].lower(), lead["Address"].lower())
                    if key not in seen:
                        seen.add(key)
                        all_leads.append(lead)
            except Exception as e:
                print(f"  [!]  Error: {e}")

            # Respect rate limits
            if current < total_searches:
                time.sleep(SERP_REQUEST_DELAY)

    print(f"\n[OK]  Maps scraping complete -- {len(all_leads)} unique leads collected.")
    return all_leads


# ── Quick test ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    leads = scrape_all_maps_leads()
    for lead in leads[:5]:
        print(lead)
