"""
main.py — Hawaii Business Leads Scraper
Orchestrates: Google Maps search -> Email scraping -> Excel export

Caches Maps results to maps_cache.json so re-runs skip the API calls.
Delete maps_cache.json to force a fresh search.
"""

import json
import os
import sys
import time

# Fix Unicode output on Windows
sys.stdout.reconfigure(encoding="utf-8")
from maps_scraper import scrape_all_maps_leads
from email_scraper import scrape_emails
from export import save_to_excel
from config import OUTPUT_FILE

CACHE_FILE = "maps_cache.json"


def main():
    print("=" * 60)
    print("  [*]  Hawaii Business Leads Scraper")
    print("=" * 60)

    start = time.time()

    # ── Step 1: Google Maps search via SerpAPI ──────────────────────────────
    if os.path.exists(CACHE_FILE):
        print(f"\n>>  STEP 1 / 3 -- Loading cached Maps results from {CACHE_FILE}...")
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            leads = json.load(f)
        print(f"   Loaded {len(leads)} leads from cache.")
    else:
        print("\n>>  STEP 1 / 3 -- Searching Google Maps via SerpAPI...\n")
        leads = scrape_all_maps_leads()

        if not leads:
            print("\n[FAIL]  No leads found. Check your SerpAPI key and search settings.")
            sys.exit(1)

        # Cache results to avoid re-spending API credits
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(leads, f, indent=2, ensure_ascii=False)
        print(f"   Cached {len(leads)} leads to {CACHE_FILE}")

    # ── Step 2: Scrape emails from business websites ────────────────────────
    print("\n>>  STEP 2 / 3 -- Scraping emails from business websites...\n")
    leads = scrape_emails(leads)

    # Save emails back into the cache JSON
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(leads, f, indent=2, ensure_ascii=False)
    print(f"   Updated {CACHE_FILE} with emails.")

    # ── Step 3: Export to Excel ─────────────────────────────────────────────
    print("\n>>  STEP 3 / 3 -- Exporting to Excel...\n")
    save_to_excel(leads, OUTPUT_FILE)

    # ── Summary ─────────────────────────────────────────────────────────────
    elapsed = time.time() - start
    total = len(leads)
    with_email = sum(1 for l in leads if l.get("Email"))
    with_phone = sum(1 for l in leads if l.get("Phone"))
    with_website = sum(1 for l in leads if l.get("Website"))

    print("\n" + "=" * 60)
    print("  [REPORT]  Summary")
    print("=" * 60)
    print(f"  Total unique leads : {total}")
    print(f"  With phone         : {with_phone}")
    print(f"  With website       : {with_website}")
    print(f"  With email         : {with_email}")
    print(f"  Output file        : {OUTPUT_FILE}")
    print(f"  Time elapsed       : {elapsed:.1f}s")
    print("=" * 60)


if __name__ == "__main__":
    main()
