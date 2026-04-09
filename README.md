# Google Local Business Scraper

A small Python tool that queries **Google Places API (New)** [Text Search](https://developers.google.com/maps/documentation/places/web-service/text-search) for local businesses across US cities. Search phrases are aligned with **Sail** job categories (home repair, cleaning, tutoring, etc.—see `categories.py`).

## Prerequisites

- **Python 3.10+** (uses `list[str]` style hints; adjust if you use an older Python)
- A **Google Cloud** project with **Places API (New)** enabled and an API key that can call it

## Google Cloud setup

1. In [Google Cloud Console](https://console.cloud.google.com/), create or select a project.
2. Enable **Places API (New)** (not only the legacy Places API).
3. Create an **API key** (APIs & Services → Credentials). Restrict the key to Places API (New) if you use key restrictions.
4. Billing must be enabled on the project if Google requires it for this API.

## Installation

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## API key

The scraper reads the environment variable **`GOOGLE_PLACES_API_KEY`**.

**Option A — export in the shell**

```bash
export GOOGLE_PLACES_API_KEY="your_key_here"
```

**Option B — copy the example file and load it**

```bash
cp .env.example .env
# Edit .env and set GOOGLE_PLACES_API_KEY=...
set -a && source .env && set +a   # bash/zsh: load vars for this session
```

There is no `python-dotenv` dependency; if you use a `.env` file, load it with your shell or another tool you prefer.

## Usage

Run the main script **`run_scraper.py`**. It combines each selected city with each selected Sail category into a text query (e.g. handyman-style terms + city + state), applies a **location bias** around the city center, and collects unique places (deduplicated by `place_id`).

### Basic examples

```bash
# CSV output (default), all built-in cities and all categories
python run_scraper.py --out businesses.csv

# JSON output, limit pagination, slow down between pages
python run_scraper.py --out data.json --format json --max-pages 2 --delay 2
```

### Command-line options

| Option | Default | Description |
|--------|---------|-------------|
| `--out` | `businesses.csv` | Output file path (directories are created if needed) |
| `--format` | `csv` | `csv` or `json` |
| `--cities` | `all` | Comma-separated `"City,ST"` values, or `all` for the list in `us_cities.py` |
| `--categories` | `all` | Comma-separated category names from `categories.py`, or `all` |
| `--max-pages` | `3` | Max result pages per query (API returns up to 20 places per page) |
| `--delay` | `2.0` | Seconds to wait between paginated requests (same city/category) |
| `--between-queries` | `0.5` | Seconds to pause between different city/category combinations |

### Cities and categories

- **Cities** must match entries in `us_cities.py` exactly as `"Name,ST"` (e.g. `Austin,TX`, `New York,NY`). Unknown names print a warning and are skipped.
- **Categories** must be one of the strings in `SAIL_CATEGORIES` in `categories.py` (e.g. `Home Repair`, `Pet Care`).

Examples:

```bash
# Only a few cities and categories
python run_scraper.py --out austin.csv \
  --cities "Austin,TX,San Antonio,TX" \
  --categories "Cleaning,Pet Care"
```

### Output fields

Each row/object includes fields such as: `sail_category`, `city_query`, `place_id`, `name`, `formatted_address`, `phone`, `rating`, `user_rating_count`, `website`, `google_maps_url`, `latitude`, `longitude`, `business_status`, `types` (pipe-separated).

## Customizing the project

- **More cities**: edit `US_CITIES` in `us_cities.py` (name, state, lat/lng for bias).
- **Categories / search phrases**: edit `SAIL_CATEGORIES` and `CATEGORY_SEARCH_PHRASES` in `categories.py`.

## Notes

- **Quotas and cost**: Text Search is billed per request; many cities × categories × pages can add up. Use `--cities`, `--categories`, and `--max-pages` to limit scope while testing.
- **Errors**: API failures surface as `RuntimeError` messages on stderr for the failing city/category pair; the script continues with other combinations when possible.
- **Duplicates**: The same business can appear under different category queries; the script deduplicates by `place_id` within a single run.
