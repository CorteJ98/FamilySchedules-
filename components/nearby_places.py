"""Step 3: Nearby Places Lookup (atomic protocol: OpenStreetMap Overpass)."""

import requests

from components.common import (
    OVERPASS_URLS, REQUEST_TIMEOUT, SEARCH_RADIUS_M, USER_AGENT,
)

# Backup places, used ONLY if the online place search fails. They are real
# parks near the sample address, so the rest of the workflow can still run.
BACKUP_PLACES = [
    {"name": "Bryant Park", "type": "park", "lat": 40.7536, "lon": -73.9832},
    {"name": "Madison Square Park", "type": "park", "lat": 40.7421, "lon": -73.9879},
    {"name": "Greeley Square", "type": "park", "lat": 40.7490, "lon": -73.9881},
]


def find_nearby_places(lat, lon):
    query = (
        "[out:json][timeout:25];"
        'nwr["leisure"~"^(park|playground|pitch)$"]["name"]'
        "(around:%d,%f,%f);"
        "out center 40;" % (SEARCH_RADIUS_M, lat, lon)
    )
    elements = None
    for url in OVERPASS_URLS:
        try:
            response = requests.post(
                url,
                data={"data": query},
                headers={"User-Agent": USER_AGENT},
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            elements = response.json().get("elements", [])
            print("   Got places from %s" % url.split("/")[2])
            break
        except (requests.RequestException, ValueError) as error:
            print("   Could not use %s (%s)" % (url.split("/")[2], type(error).__name__))
    if elements is None:
        print("   WARNING: every place-search server failed.")
        print("   Using BACKUP sample places instead.")
        return [dict(place) for place in BACKUP_PLACES]

    places = []
    seen = set()
    for item in elements:
        tags = item.get("tags", {})
        name = tags.get("name")
        center = item if "lat" in item else item.get("center")
        if not name or not center or name in seen:
            continue
        seen.add(name)
        places.append({
            "name": name,
            "type": tags.get("leisure", "park"),
            "lat": center["lat"],
            "lon": center["lon"],
        })
    if not places:
        print("   WARNING: no places returned. Using BACKUP sample places instead.")
        return [dict(place) for place in BACKUP_PLACES]
    return places[:15]
