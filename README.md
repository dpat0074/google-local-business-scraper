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

### Troubleshooting `403` / `SERVICE_DISABLED` / “Places API (New) has not been used…”

Google Cloud lists **two** different products:

| Enable this | Not sufficient by itself |
|-------------|---------------------------|
| **Places API (New)** — API name `places.googleapis.com` | **Places API** (legacy) |

This app calls the **New** API (`places.googleapis.com`). If you only enabled the legacy **Places API**, you will still get `403` with `SERVICE_DISABLED` for Places API (New).

1. Open **[APIs & Services → Library](https://console.cloud.google.com/apis/library)** and select the **same** project your API key belongs to (the error JSON shows a project number; confirm it matches in the project picker).
2. Search for **“Places API (New)”** and click **Enable** (not only “Places API”).
3. Alternatively use the activation URL from the error message, or:  
   `https://console.developers.google.com/apis/api/places.googleapis.com/overview?project=YOUR_PROJECT_ID`
4. Wait **a few minutes** after enabling; changes can take time to propagate.
5. Confirm **Maps Platform / Places** billing rules for your account—some projects require a billing account even with free tier credits.

Also verify **`GOOGLE_PLACES_API_KEY`** is a key from that same project (Credentials → copy key → re-export or reload your `.env`).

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
| `--cities` | `all` | `all`, or one or more `"City,ST"` pairs (commas only *between* city and state). A unique city name alone works (e.g. `Charlotte`). Separate multiple groups with `;` if needed |
| `--categories` | `all` | Comma-separated category names from `categories.py`, or `all` |
| `--max-pages` | `3` | Max result pages per query (API returns up to 20 places per page) |
| `--delay` | `2.0` | Seconds to wait between paginated requests (same city/category) |
| `--between-queries` | `0.5` | Seconds to pause between different city/category combinations |

### Cities and categories

- **Cities** must match entries in `us_cities.py`. Use **`Name,ST`** (e.g. `Charlotte,NC`, `New York,NY`). If the city name appears only once in the list, you can use **just the name** (e.g. `Charlotte`). Multiple cities in one argument look like `Austin,TX,San Diego,CA` (pairs of name + state). Use **`;`** to separate entries that would otherwise be ambiguous.
- **Categories** must be one of the strings in `SAIL_CATEGORIES` in `categories.py` (e.g. `Home Repair`, `Pet Care`).

Examples:

```bash
# Only a few cities and categories
python run_scraper.py --out austin.csv \
  --cities "Austin,TX,San Antonio,TX" \
  --categories "Cleaning,Pet Care"
```

### Output fields

Each row/object includes: `sail_category`, `city_query`, `place_id`, `name`, `formatted_address`, `phone` (national format when Google provides it, otherwise international `+…`), `rating`, `user_rating_count`, **pricing** (see below), `website`, `google_maps_url`, `latitude`, `longitude`, `business_status`, `types` (pipe-separated).

**Pricing (from Google Places only when present):** Google does **not** expose per-service menus or itemized prices. The API may still provide:

| Column | Meaning |
|--------|--------|
| `price_level` | Coarse bucket, e.g. `PRICE_LEVEL_INEXPENSIVE` … `PRICE_LEVEL_VERY_EXPENSIVE`, or `PRICE_LEVEL_FREE` |
| `price_currency` | ISO 4217 code when a monetary range exists |
| `price_range_min` / `price_range_max` | Bounds parsed from Google’s `priceRange` (strings; often empty for non-dining businesses) |
| `price_range` | Short human-readable summary when bounds exist |

Many local service listings have **no** price fields; those columns are left empty.

## Customizing the project

- **More cities**: edit `US_CITIES` in `us_cities.py` (name, state, lat/lng for bias).
- **Categories / search phrases**: edit `SAIL_CATEGORIES` and `CATEGORY_SEARCH_PHRASES` in `categories.py`.

## Notes

- **Quotas and cost**: Text Search is billed per request; many cities × categories × pages can add up. Use `--cities`, `--categories`, and `--max-pages` to limit scope while testing.
- **Errors**: API failures surface as `RuntimeError` messages on stderr for the failing city/category pair; the script continues with other combinations when possible.
- **Duplicates**: The same business can appear under different category queries; the script deduplicates by `place_id` within a single run.
