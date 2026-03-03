"""
email_scraper.py — Visit business websites with Playwright and extract email addresses.
Saves progress after every website so it can resume if interrupted.
"""

import asyncio
import json
import re
import time
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright
from config import EMAIL_SCRAPE_TIMEOUT, EMAIL_SCRAPE_MAX_PAGES, WEBSITE_REQUEST_DELAY

PROGRESS_FILE = "email_progress.json"

# Regex to find email addresses (simple but effective)
EMAIL_RE = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)

# Common pages where contact info lives
CONTACT_PATHS = ["/contact", "/contact-us", "/about", "/about-us"]

# Emails to ignore (generic / not useful for outreach)
IGNORE_PATTERNS = {
    "example.com", "sentry.io", "wixpress.com", "wordpress.com",
    "squarespace.com", "godaddy.com", "googleapis.com",
}


def _is_valid_email(email: str) -> bool:
    """Filter out junk emails (image filenames, tracking pixels, etc.)."""
    email = email.lower()
    if any(domain in email for domain in IGNORE_PATTERNS):
        return False
    # Skip emails that look like filenames
    if email.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")):
        return False
    return True


def _find_contact_links(page_url: str, html: str) -> list[str]:
    """Return URLs on the page that likely lead to a contact page."""
    links: list[str] = []
    # Quick regex to grab href values
    for match in re.finditer(r'href=["\']([^"\']+)["\']', html, re.IGNORECASE):
        href = match.group(1).lower()
        if any(path in href for path in CONTACT_PATHS):
            full_url = urljoin(page_url, match.group(1))
            # Only follow links on the same domain
            if urlparse(full_url).netloc == urlparse(page_url).netloc:
                links.append(full_url)
    return list(set(links))


async def _scrape_emails_from_site(browser, url: str) -> set[str]:
    """
    Open a website, check the homepage + any contact-like pages for emails.
    Returns a set of valid email strings.
    """
    emails: set[str] = set()

    try:
        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            java_script_enabled=True,
        )
        page = await context.new_page()

        # ── Visit homepage ──────────────────────────────────────────────────
        await page.goto(url, timeout=EMAIL_SCRAPE_TIMEOUT * 1000, wait_until="domcontentloaded")
        html = await page.content()

        # Extract emails from homepage
        for email in EMAIL_RE.findall(html):
            if _is_valid_email(email):
                emails.add(email.lower())

        # ── Visit contact-like pages ────────────────────────────────────────
        contact_links = _find_contact_links(url, html)
        pages_visited = 1

        for link in contact_links:
            if pages_visited >= EMAIL_SCRAPE_MAX_PAGES:
                break
            try:
                await page.goto(link, timeout=EMAIL_SCRAPE_TIMEOUT * 1000, wait_until="domcontentloaded")
                html = await page.content()
                for email in EMAIL_RE.findall(html):
                    if _is_valid_email(email):
                        emails.add(email.lower())
                pages_visited += 1
            except Exception:
                continue

        await context.close()

    except Exception as e:
        print(f"    [!]  Could not scrape {url}: {e}")

    return emails


async def _scrape_all_emails_async(leads: list[dict]) -> list[dict]:
    """Async loop that visits each lead's website and enriches with emails.
    Saves progress after each website so it can be resumed."""

    # Load any previous progress
    scraped_map: dict[str, str] = {}
    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            scraped_map = json.load(f)  # {url: "email1; email2" or ""}
        print(f"   Loaded progress: {len(scraped_map)} websites already scraped.")
    except FileNotFoundError:
        pass

    leads_with_websites = [l for l in leads if l.get("Website")]
    total = len(leads_with_websites)

    # Apply cached results and figure out what still needs scraping
    remaining = []
    for lead in leads_with_websites:
        url = lead["Website"]
        if url in scraped_map:
            if scraped_map[url]:
                lead["Email"] = scraped_map[url]
        else:
            remaining.append(lead)

    already_done = total - len(remaining)
    print(f"\n[EMAIL]  {total} websites total, {already_done} already done, {len(remaining)} remaining...")

    if not remaining:
        print("   All websites already scraped! Using cached results.")
    else:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)

            for i, lead in enumerate(remaining, 1):
                url = lead["Website"]
                if not url.startswith("http"):
                    url = "https://" + url

                print(f"  [{already_done + i}/{total}] {lead['Business Name']} -- {url}")
                emails = await _scrape_emails_from_site(browser, url)

                if emails:
                    lead["Email"] = "; ".join(sorted(emails))
                    print(f"          [EMAIL]  Found: {lead['Email']}")
                else:
                    print(f"          (no emails found)")

                # Save progress after each website
                scraped_map[lead["Website"]] = lead.get("Email", "")
                with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
                    json.dump(scraped_map, f, indent=2, ensure_ascii=False)

                if i < len(remaining):
                    await asyncio.sleep(WEBSITE_REQUEST_DELAY)

            await browser.close()

    emails_found = sum(1 for l in leads if l.get("Email"))
    print(f"\n[OK]  Email scraping complete -- found emails for {emails_found}/{len(leads)} leads.")
    return leads


def scrape_emails(leads: list[dict]) -> list[dict]:
    """
    Synchronous entry point. Visit each lead's website with Playwright
    and add any discovered email addresses.

    Args:
        leads: list of lead dicts (modified in place and returned)
    Returns:
        The same list with the "Email" field populated where possible.
    """
    return asyncio.run(_scrape_all_emails_async(leads))


# ── Quick test ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_leads = [
        {
            "Business Name": "Test Biz",
            "Category": "test",
            "Address": "123 Main St",
            "Phone": "808-555-1234",
            "Website": "https://example.com",
            "Email": "",
            "Island": "Oahu",
        }
    ]
    scrape_emails(test_leads)
    print(test_leads)
