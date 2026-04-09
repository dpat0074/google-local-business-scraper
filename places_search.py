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
        "places.rating",
        "places.userRatingCount",
        "places.websiteUri",
        "places.googleMapsUri",
        "places.location",
        "places.businessStatus",
        "places.types",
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
    return {
        "sail_category": sail_category,
        "city_query": city_label,
        "place_id": pid,
        "name": name,
        "formatted_address": place.get("formattedAddress", ""),
        "phone": place.get("nationalPhoneNumber", ""),
        "rating": place.get("rating"),
        "user_rating_count": place.get("userRatingCount"),
        "website": place.get("websiteUri", ""),
        "google_maps_url": place.get("googleMapsUri", ""),
        "latitude": loc.get("latitude"),
        "longitude": loc.get("longitude"),
        "business_status": place.get("businessStatus", ""),
        "types": "|".join(place.get("types") or []),
    }
