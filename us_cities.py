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
    # Secondary cities & close-in suburbs near the metros above (satellite / bedroom communities).
    # New York metro
    USCity("Newark", "NJ", 40.7357, -74.1724),
    USCity("Jersey City", "NJ", 40.7178, -74.0431),
    USCity("Yonkers", "NY", 40.9312, -73.8987),
    USCity("Stamford", "CT", 41.0534, -73.5387),
    # Los Angeles metro
    USCity("Long Beach", "CA", 33.7701, -118.1937),
    USCity("Anaheim", "CA", 33.8366, -117.9143),
    USCity("Pasadena", "CA", 34.1478, -118.1445),
    USCity("Glendale", "CA", 34.1425, -118.2551),
    USCity("Santa Monica", "CA", 34.0195, -118.4912),
    # Chicago metro
    USCity("Aurora", "IL", 41.7606, -88.3201),
    USCity("Naperville", "IL", 41.7508, -88.1535),
    USCity("Evanston", "IL", 42.0451, -87.6877),
    # Houston metro
    USCity("Sugar Land", "TX", 29.6197, -95.6349),
    USCity("The Woodlands", "TX", 30.1588, -95.4894),
    USCity("Pearland", "TX", 29.5636, -95.2860),
    # Phoenix metro
    USCity("Mesa", "AZ", 33.4155, -111.8315),
    USCity("Scottsdale", "AZ", 33.4942, -111.9261),
    USCity("Chandler", "AZ", 33.3062, -111.8413),
    USCity("Glendale", "AZ", 33.5387, -112.1860),
    # Philadelphia metro
    USCity("Camden", "NJ", 39.9259, -75.1196),
    USCity("Wilmington", "DE", 39.7447, -75.5484),
    USCity("King of Prussia", "PA", 40.0906, -75.3935),
    # San Antonio metro
    USCity("New Braunfels", "TX", 29.7030, -98.1245),
    # San Diego metro
    USCity("Chula Vista", "CA", 32.6401, -117.0842),
    USCity("Oceanside", "CA", 33.1959, -117.3795),
    # Dallas–Fort Worth metro
    USCity("Plano", "TX", 33.0198, -96.6989),
    USCity("Irving", "TX", 32.8140, -96.9489),
    USCity("Arlington", "TX", 32.7357, -97.1081),
    # San Jose / South Bay (near SF & San Jose primaries)
    USCity("Fremont", "CA", 37.5485, -121.9886),
    USCity("Sunnyvale", "CA", 37.3688, -122.0363),
    USCity("Santa Clara", "CA", 37.3541, -121.9552),
    # Austin metro
    USCity("Round Rock", "TX", 30.5083, -97.6789),
    USCity("Cedar Park", "TX", 30.5052, -97.8203),
    # Jacksonville metro
    USCity("St. Augustine", "FL", 29.8944, -81.3117),
    # Columbus metro
    USCity("Dublin", "OH", 40.0992, -83.1141),
    USCity("Westerville", "OH", 40.1262, -82.9291),
    # Charlotte metro (incl. northern SC suburbs)
    USCity("Gastonia", "NC", 35.2621, -81.1873),
    USCity("Concord", "NC", 35.4088, -80.5795),
    USCity("Rock Hill", "SC", 34.9249, -81.0251),
    # San Francisco Bay Area (East Bay)
    USCity("Oakland", "CA", 37.8044, -122.2712),
    USCity("Berkeley", "CA", 37.8715, -122.2730),
    # Indianapolis metro
    USCity("Carmel", "IN", 39.9784, -86.1180),
    USCity("Fishers", "IN", 39.9567, -85.9663),
    # Seattle metro
    USCity("Tacoma", "WA", 47.2529, -122.4443),
    USCity("Bellevue", "WA", 47.6101, -122.2015),
    USCity("Everett", "WA", 47.9789, -122.2021),
    # Denver metro
    USCity("Aurora", "CO", 39.7294, -104.8319),
    USCity("Lakewood", "CO", 39.7047, -105.0814),
    USCity("Boulder", "CO", 40.0150, -105.2705),
    # Boston metro
    USCity("Cambridge", "MA", 42.3736, -71.1097),
    USCity("Quincy", "MA", 42.2529, -71.0023),
    # Nashville metro
    USCity("Franklin", "TN", 35.9251, -86.8689),
    USCity("Murfreesboro", "TN", 35.8456, -86.3903),
    # Detroit metro
    USCity("Warren", "MI", 42.5145, -83.0147),
    USCity("Ann Arbor", "MI", 42.2808, -83.7430),
    USCity("Troy", "MI", 42.6064, -83.1498),
    # Portland OR / SW Washington
    USCity("Vancouver", "WA", 45.6387, -122.6615),
    USCity("Beaverton", "OR", 45.4871, -122.8037),
    USCity("Hillsboro", "OR", 45.5229, -122.9898),
    # Las Vegas metro
    USCity("Henderson", "NV", 36.0395, -115.0362),
    USCity("North Las Vegas", "NV", 36.1989, -115.1175),
    # Miami / Broward
    USCity("Fort Lauderdale", "FL", 26.1224, -80.1373),
    USCity("Hialeah", "FL", 25.8576, -80.2781),
    USCity("Hollywood", "FL", 26.0112, -80.1495),
    # Atlanta metro
    USCity("Sandy Springs", "GA", 33.9304, -84.3733),
    USCity("Roswell", "GA", 34.0232, -84.3616),
    USCity("Marietta", "GA", 33.9526, -84.5499),
]
