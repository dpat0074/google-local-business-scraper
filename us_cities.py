"""
Sample US cities (name, state abbreviation, approximate center for location bias).
Expand or replace with your own list / CSV import.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class USCity:
    name: str
    state: str  # two-letter
    lat: float
    lng: float


# Major metros — add more rows as needed.
US_CITIES: list[USCity] = [
    USCity("New York", "NY", 40.7128, -74.0060),
    USCity("Los Angeles", "CA", 34.0522, -118.2437),
    USCity("Chicago", "IL", 41.8781, -87.6298),
    USCity("Houston", "TX", 29.7604, -95.3698),
    USCity("Phoenix", "AZ", 33.4484, -112.0740),
    USCity("Philadelphia", "PA", 39.9526, -75.1652),
    USCity("San Antonio", "TX", 29.4241, -98.4936),
    USCity("San Diego", "CA", 32.7157, -117.1611),
    USCity("Dallas", "TX", 32.7767, -96.7970),
    USCity("San Jose", "CA", 37.3382, -121.8863),
    USCity("Austin", "TX", 30.2672, -97.7431),
    USCity("Jacksonville", "FL", 30.3322, -81.6557),
    USCity("Fort Worth", "TX", 32.7555, -97.3308),
    USCity("Columbus", "OH", 39.9612, -82.9988),
    USCity("Charlotte", "NC", 35.2271, -80.8431),
    USCity("San Francisco", "CA", 37.7749, -122.4194),
    USCity("Indianapolis", "IN", 39.7684, -86.1581),
    USCity("Seattle", "WA", 47.6062, -122.3321),
    USCity("Denver", "CO", 39.7392, -104.9903),
    USCity("Boston", "MA", 42.3601, -71.0589),
    USCity("Nashville", "TN", 36.1627, -86.7816),
    USCity("Detroit", "MI", 42.3314, -83.0458),
    USCity("Portland", "OR", 45.5152, -122.6784),
    USCity("Las Vegas", "NV", 36.1699, -115.1398),
    USCity("Miami", "FL", 25.7617, -80.1918),
    USCity("Atlanta", "GA", 33.7490, -84.3880),
]
