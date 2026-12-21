"""Settings and small helpers shared by the workflow components."""

import math

USER_AGENT = "FamilySchedulesCourseProject/0.1 (student project)"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
# Several free public Overpass servers; the program tries them in order.
OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
REQUEST_TIMEOUT = 30

SEARCH_RADIUS_M = 1500      # how far from home to look for places
DAY_START = "08:00"         # earliest time of day to plan activities
MIN_SLOT_MINUTES = 45       # ignore free gaps shorter than this
MIN_ACTIVITY_MINUTES = 20   # skip options with less than this much play time
MAX_ACTIVITY_MINUTES = 60   # do not plan more than this per outing
MAX_OPTIONS = 5             # how many outings go in the weekly plan

SPEEDS_KMH = {"walk": 4.8, "bike": 14.0, "transit": 20.0, "car": 30.0}
DETOUR_FACTOR = 1.3         # streets are longer than a straight line

DAY_NAMES = {
    "Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday",
    "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday",
}
DAY_ORDER = list(DAY_NAMES.keys())


def to_minutes(hhmm):
    """'15:30' -> 930 (minutes since midnight)."""
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def to_hhmm(total_minutes):
    """930 -> '15:30'."""
    return "%02d:%02d" % (total_minutes // 60, total_minutes % 60)


def distance_km(lat1, lon1, lat2, lon2):
    """Straight-line distance between two points on Earth (haversine)."""
    radius = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))
