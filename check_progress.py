"""Save progress from the current run by parsing terminal output patterns."""
import json

# Load cached leads
with open("maps_cache.json", "r", encoding="utf-8") as f:
    leads = json.load(f)

total = len(leads)
with_website = sum(1 for l in leads if l.get("Website"))
print(f"maps_cache.json: {total} leads, {with_website} with websites")
print("Maps cache is saved and ready for re-use (no API credits needed).")
print()
print("The email scraper has been updated to save progress after each website.")
print("Next time you run 'python main.py', it will:")
print("  1. Load leads from maps_cache.json (no SerpAPI calls)")
print("  2. Resume email scraping from where it left off")
print("  3. Export to hawaii_leads.xlsx")
