#!/usr/bin/env python3
"""
Collect local business listings from Google (Places API New) for US cities
and Sail job categories.

Usage:
  export GOOGLE_PLACES_API_KEY=...
  python run_scraper.py --out businesses.csv
  python run_scraper.py --out data.json --format json --max-pages 2 --delay 2
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

from categories import CATEGORY_SEARCH_PHRASES, SAIL_CATEGORIES
from places_search import flatten_place, iter_all_places, load_api_key, location_bias_rectangle
from us_cities import US_CITIES, USCity


def build_query(city: USCity, sail_category: str) -> str:
    phrase = CATEGORY_SEARCH_PHRASES[sail_category]
    return f"{phrase} in {city.name} {city.state}"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Sail-aligned Google Places local business fetcher")
    p.add_argument("--out", default="businesses.csv", help="Output file path")
    p.add_argument("--format", choices=("csv", "json"), default="csv")
    p.add_argument(
        "--cities",
        default="all",
        help='Cities: "all", or "City,ST" pairs (e.g. Charlotte,NC), optional city-only if unique; '
        'multiple: use commas only inside each pair (Austin,TX,San Diego,CA) or separate with ";"',
    )
    p.add_argument(
        "--categories",
        default="all",
        help='Comma-separated Sail category names or "all"',
    )
    p.add_argument("--max-pages", type=int, default=3, help="Max result pages per query (API max 20/page)")
    p.add_argument("--delay", type=float, default=2.0, help="Seconds between paginated requests")
    p.add_argument(
        "--between-queries",
        type=float,
        default=0.5,
        help="Seconds pause between different city/category queries",
    )
    return p.parse_args()


def _city_key(c: USCity) -> str:
    return f"{c.name},{c.state}"


def _lookup_city_by_key(key: str) -> USCity | None:
    k = key.strip().lower()
    return next((c for c in US_CITIES if _city_key(c).lower() == k), None)


def _resolve_city_segment(segment: str) -> list[USCity]:
    """Parse one cities argument chunk: 'Charlotte', 'Charlotte,NC', or 'Austin,TX,San Diego,CA'."""
    parts = [p.strip() for p in segment.split(",") if p.strip()]
    if not parts:
        return []
    if len(parts) == 1:
        token = parts[0]
        by_key = _lookup_city_by_key(token)
        if by_key:
            return [by_key]
        name_matches = [c for c in US_CITIES if c.name.lower() == token.lower()]
        if len(name_matches) == 1:
            return [name_matches[0]]
        if len(name_matches) > 1:
            opts = "; ".join(_city_key(c) for c in name_matches)
            print(
                f"Warning: ambiguous city '{token}' — use 'Name,ST' (choices: {opts})",
                file=sys.stderr,
            )
            return []
        print(f"Warning: unknown city '{token}' — use 'Name,ST' from us_cities.py", file=sys.stderr)
        return []
    if len(parts) % 2 != 0:
        print(
            f"Warning: bad city list '{segment}' — use pairs City,ST or separate groups with ';'",
            file=sys.stderr,
        )
        return []
    out: list[USCity] = []
    for i in range(0, len(parts), 2):
        key = f"{parts[i]},{parts[i + 1]}"
        found = _lookup_city_by_key(key)
        if found:
            out.append(found)
        else:
            print(f"Warning: unknown city '{key}' — use 'Name,ST' from us_cities.py", file=sys.stderr)
    return out


def resolve_cities(spec: str) -> list[USCity]:
    if spec.strip().lower() == "all":
        return list(US_CITIES)
    out: list[USCity] = []
    for segment in spec.split(";"):
        segment = segment.strip()
        if not segment:
            continue
        out.extend(_resolve_city_segment(segment))
    return out


def resolve_categories(spec: str) -> list[str]:
    if spec.strip().lower() == "all":
        return list(SAIL_CATEGORIES)
    out: list[str] = []
    for part in spec.split(","):
        part = part.strip()
        if part in SAIL_CATEGORIES:
            out.append(part)
        elif part:
            print(f"Warning: unknown category '{part}'", file=sys.stderr)
    return out


def main() -> None:
    args = parse_args()
    api_key = load_api_key()
    cities = resolve_cities(args.cities)
    categories = resolve_categories(args.categories)
    if not cities or not categories:
        raise SystemExit("No cities or categories to process.")

    rows: list[dict] = []
    seen_ids: set[str] = set()

    for city in cities:
        label = f"{city.name}, {city.state}"
        bias = location_bias_rectangle(city.lat, city.lng)
        for sail_category in categories:
            q = build_query(city, sail_category)
            try:
                for place in iter_all_places(
                    api_key,
                    q,
                    location_bias=bias,
                    max_pages=args.max_pages,
                    pause_seconds=args.delay,
                ):
                    flat = flatten_place(place, sail_category=sail_category, city_label=label)
                    pid = flat["place_id"]
                    if pid and pid in seen_ids:
                        continue
                    if pid:
                        seen_ids.add(pid)
                    rows.append(flat)
            except RuntimeError as e:
                print(f"Error for {label} / {sail_category}: {e}", file=sys.stderr)
            time.sleep(args.between_queries)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if args.format == "json":
        out_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    else:
        if not rows:
            out_path.write_text("", encoding="utf-8")
            print("No rows written.")
            return
        fieldnames = list(rows[0].keys())
        with out_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)

    print(f"Wrote {len(rows)} unique places to {out_path}")


if __name__ == "__main__":
    main()
