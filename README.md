# Web Scraping Toolkit

Clean, reusable Python scrapers for extracting structured data from any website
and delivering it as CSV / Excel / Google Sheets.

## What's inside

- **`scraper_simplu.py`** — `requests` + BeautifulSoup scraper for static sites
  (directories, catalogs, listings). Fast and lightweight.
- **`scraper_javascript.py`** — Playwright scraper for JavaScript-heavy sites
  (modern web apps, dynamically loaded content).

## Features

- Automatic pagination handling
- Polite rate limiting (won't hammer the target site)
- Graceful error handling (won't crash on a missing field)
- Clean output: CSV or Excel, ready to use
- Realistic browser headers

## Usage

```bash
pip install requests beautifulsoup4 pandas lxml openpyxl playwright
playwright install chromium

python scraper_simplu.py       # for static sites
python scraper_javascript.py   # for JavaScript sites
```

Configure the target URL, page range, and field selectors at the top of each file.

## Note

These scrapers are intended for public data and legitimate use only.
They respect rate limits and do not bypass logins or authentication.
