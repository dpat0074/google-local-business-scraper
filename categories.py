"""
Job categories aligned with Sail (PostJob.jsx JOB_CATEGORIES), excluding "Other".
Each Sail label maps to Google-friendly search terms for Text Search.
"""

SAIL_CATEGORIES = [
    "Home Repair",
    "Cleaning",
    "Laundry",
    "Moving & Packing",
    "Delivery",
    "Gardening",
    "Yard Work",
    "Pet Care",
    "Tutoring",
    "Tech Support",
    "Car Help",
]

# Phrases appended after the city/state in the text query (keeps results local-relevant).
CATEGORY_SEARCH_PHRASES: dict[str, str] = {
    "Home Repair": "handyman home repair services",
    "Cleaning": "house cleaning maid service",
    "Laundry": "laundry wash and fold service",
    "Moving & Packing": "moving company packing services",
    "Delivery": "local courier delivery service",
    "Gardening": "gardening landscaping service",
    "Yard Work": "yard work lawn mowing service",
    "Pet Care": "pet grooming dog walking service",
    "Tutoring": "tutoring education service",
    "Tech Support": "computer repair IT support",
    "Car Help": "auto repair mobile mechanic",
}
