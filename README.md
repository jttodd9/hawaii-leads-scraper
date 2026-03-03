# Hawaii Business Leads Scraper

Automated tool that finds business leads in Hawaii using Google Maps (via SerpAPI) and scrapes contact emails from their websites.

## Features

- Searches Google Maps for businesses by category and location
- Extracts: Business Name, Category, Address, Phone, Website, Island
- Visits each business website with Playwright to find email addresses
- Deduplicates results
- Exports to a formatted Excel spreadsheet (`hawaii_leads.xlsx`)

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Get a SerpAPI key

- Sign up at [serpapi.com](https://serpapi.com) (free tier = 100 searches/month)
- Set your key in **one** of these ways:
  - Edit `config.py` → set `SERPAPI_KEY = "your_key_here"`
  - Or set an environment variable: `set SERPAPI_KEY=your_key_here` (Windows) / `export SERPAPI_KEY=your_key_here` (Mac/Linux)

### 3. Customize your search

Edit `config.py` to change:

| Setting | Description |
|---------|-------------|
| `CATEGORIES` | Business types to search for |
| `LOCATIONS` | Cities/areas to search (currently Oahu only) |
| `EMAIL_SCRAPE_TIMEOUT` | Max seconds per website visit |
| `EMAIL_SCRAPE_MAX_PAGES` | How many pages to check per site |
| `OUTPUT_FILE` | Output filename (default: `hawaii_leads.xlsx`) |

## Usage

```bash
python main.py
```

The script will:
1. Search Google Maps for each category × location combo
2. Visit each business website to find email addresses
3. Save results to `hawaii_leads.xlsx`

## Project Structure

```
hawaii-leads-scraper/
├── main.py             # Entry point — runs the full pipeline
├── config.py           # All settings (categories, locations, API key)
├── maps_scraper.py     # SerpAPI Google Maps search
├── email_scraper.py    # Playwright-based email extraction
├── export.py           # Excel export with pandas
├── requirements.txt    # Python dependencies
└── README.md
```

## Notes

- **SerpAPI free tier**: 100 searches/month. Each category × location = 1 search. Default config = 5 categories × 5 locations = 25 searches per run.
- **Email scraping**: Some sites block headless browsers or load emails via JavaScript that may not render. Results will vary.
- **Be respectful**: The default delays between requests are set to avoid overwhelming servers.
