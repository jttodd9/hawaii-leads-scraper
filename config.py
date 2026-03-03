"""
Configuration for Hawaii Business Leads Scraper
Edit these settings to customize your search.
"""

# ─── SerpAPI Key ────────────────────────────────────────────────────────────────
# Sign up free at https://serpapi.com  (100 searches/month on free plan)
# Set as environment variable SERPAPI_KEY or paste here (not recommended for git)
SERPAPI_KEY = "644feb8d9f690f7d3bb7fc2515927e39d489520232d8dff071803aa7f5a5e015"

# ─── Search Categories ──────────────────────────────────────────────────────────
# Add or remove categories as needed. Each category becomes one SerpAPI search
# per location.
CATEGORIES = [
    "physical therapy",
    "medical practice",
    "restaurant",
    "retail",
    "trucking",
]

# ─── Locations ──────────────────────────────────────────────────────────────────
# Each entry: {"query": "<search suffix>", "island": "<island label>"}
# The category is prepended, e.g. "physical therapy in Honolulu, HI"
LOCATIONS = [
    {"query": "Honolulu, HI", "island": "Oahu"},
    {"query": "Kailua, HI", "island": "Oahu"},
    {"query": "Pearl City, HI", "island": "Oahu"},
    {"query": "Aiea, HI", "island": "Oahu"},
    {"query": "Kaneohe, HI", "island": "Oahu"},
]

# ─── Output ─────────────────────────────────────────────────────────────────────
OUTPUT_FILE = "hawaii_leads.xlsx"

# ─── Scraping Behavior ──────────────────────────────────────────────────────────
# Max seconds to spend on each website when looking for emails
EMAIL_SCRAPE_TIMEOUT = 15

# Max number of internal pages to check per website for emails
EMAIL_SCRAPE_MAX_PAGES = 3

# Pause between SerpAPI requests (seconds) to stay within rate limits
SERP_REQUEST_DELAY = 2

# Pause between website visits (seconds) to be polite
WEBSITE_REQUEST_DELAY = 1
