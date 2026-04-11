"""
Google Places API (New) — Text Search.
https://developers.google.com/maps/documentation/places/web-service/text-search
"""

from __future__ import annotations

import os
import time
from typing import Any, Iterator

import requests

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"

# Fields we persist. Include nextPageToken so pagination works (see Text Search docs).
FIELD_MASK = ",".join(
    [
        "places.id",
        "places.displayName",
        "places.formattedAddress",
        "places.nationalPhoneNumber",
        "places.internationalPhoneNumber",
        "places.rating",
        "places.userRatingCount",
        "places.websiteUri",
        "places.googleMapsUri",
        "places.location",
        "places.businessStatus",
        "places.types",
        "places.priceLevel",
        "places.priceRange",
        "nextPageToken",
    ]
)


def _headers(api_key: str) -> dict[str, str]:
    return {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": FIELD_MASK,
    }


def location_bias_rectangle(lat: float, lng: float, delta: float = 0.35) -> dict[str, Any]:
    """Rough metro bounding box around a point (degrees)."""
    return {
        "rectangle": {
            "low": {"latitude": lat - delta, "longitude": lng - delta},
            "high": {"latitude": lat + delta, "longitude": lng + delta},
        }
    }


def search_text_page(
    api_key: str,
    text_query: str,
    *,
    region_code: str = "US",
    location_bias: dict[str, Any] | None = None,
    page_token: str | None = None,
    page_size: int = 20,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "textQuery": text_query,
        "pageSize": min(max(1, page_size), 20),
        "regionCode": region_code,
    }
    if location_bias is not None:
        body["locationBias"] = location_bias
    if page_token:
        body["pageToken"] = page_token

    r = requests.post(
        SEARCH_URL,
        headers=_headers(api_key),
        json=body,
        timeout=60,
    )
    if not r.ok:
        raise RuntimeError(f"Places API error {r.status_code}: {r.text}")
    return r.json()


def iter_all_places(
    api_key: str,
    text_query: str,
    *,
    region_code: str = "US",
    location_bias: dict[str, Any] | None = None,
    max_pages: int = 3,
    pause_seconds: float = 2.0,
) -> Iterator[dict[str, Any]]:
    """
    Yield place objects across pages. API caps pages per query; max_pages limits churn.
    """
    token: str | None = None
    for _ in range(max_pages):
        data = search_text_page(
            api_key,
            text_query,
            region_code=region_code,
            location_bias=location_bias,
            page_token=token,
        )
        for p in data.get("places") or []:
            yield p
        token = data.get("nextPageToken")
        if not token:
            break
        time.sleep(pause_seconds)


def _money_amount(m: dict[str, Any] | None) -> float | None:
    """Whole + fractional units from Places API Money object."""
    if not m or not isinstance(m, dict):
        return None
    try:
        u = m.get("units")
        u = float(u) if u not in (None, "") else 0.0
        n = int(m.get("nanos") or 0)
        return u + n / 1_000_000_000
    except (TypeError, ValueError):
        return None


def _format_price_range(place: dict[str, Any]) -> tuple[str, str, str, str, str]:
    """
    Return price_level, currency code, range_min, range_max, and a short display string.
    Numeric bounds come from Places API Money; endPrice is exclusive per API docs.
    """
    level = place.get("priceLevel")
    price_level = str(level) if level not in (None, "") else ""

    pr = place.get("priceRange") or {}
    start = pr.get("startPrice") if isinstance(pr, dict) else None
    end = pr.get("endPrice") if isinstance(pr, dict) else None

    cur = ""
    if isinstance(start, dict) and start.get("currencyCode"):
        cur = str(start["currencyCode"])
    elif isinstance(end, dict) and end.get("currencyCode"):
        cur = str(end["currencyCode"])

    lo = _money_amount(start) if isinstance(start, dict) else None
    hi = _money_amount(end) if isinstance(end, dict) else None

    range_min = f"{lo:g}" if lo is not None else ""
    range_max = f"{hi:g}" if hi is not None else ""

    parts: list[str] = []
    if lo is not None and hi is not None:
        parts.append(f"{cur + ' ' if cur else ''}{lo:g} – {hi:g}")
    elif lo is not None:
        parts.append(f"{cur + ' ' if cur else ''}{lo:g}+")
    elif hi is not None:
        parts.append(f"up to {cur + ' ' if cur else ''}{hi:g}")

    range_display = " | ".join(parts) if parts else ""
    return price_level, cur, range_min, range_max, range_display


def load_api_key() -> str:
    key = os.environ.get("GOOGLE_PLACES_API_KEY", "").strip()
    if not key:
        raise SystemExit(
            "Set GOOGLE_PLACES_API_KEY (see .env.example). "
            "Enable Places API (New) on your Google Cloud project."
        )
    return key


def flatten_place(place: dict[str, Any], *, sail_category: str, city_label: str) -> dict[str, Any]:
    name = (place.get("displayName") or {}).get("text") or ""
    loc = place.get("location") or {}
    pid = place.get("id") or ""
    if not pid and place.get("name"):
        pid = str(place["name"]).split("/")[-1]

    pl, pcur, pmin, pmax, pr_disp = _format_price_range(place)
    national = (place.get("nationalPhoneNumber") or "").strip()
    international = (place.get("internationalPhoneNumber") or "").strip()
    # Prefer local-format number; use E.164 international when national is missing.
    phone = national or international

    return {
        "sail_category": sail_category,
        "city_query": city_label,
        "place_id": pid,
        "name": name,
        "formatted_address": place.get("formattedAddress", ""),
        "phone": phone,
        "rating": place.get("rating"),
        "user_rating_count": place.get("userRatingCount"),
        "price_level": pl,
        "price_currency": pcur,
        "price_range_min": pmin,
        "price_range_max": pmax,
        "price_range": pr_disp,
        "website": place.get("websiteUri", ""),
        "google_maps_url": place.get("googleMapsUri", ""),
        "latitude": loc.get("latitude"),
        "longitude": loc.get("longitude"),
        "business_status": place.get("businessStatus", ""),
        "types": "|".join(place.get("types") or []),
    }
