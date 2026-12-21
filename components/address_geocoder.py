"""Step 2: Address Geocoder (atomic protocol: OpenStreetMap Nominatim)."""

import requests

from components.common import NOMINATIM_URL, REQUEST_TIMEOUT, USER_AGENT


def geocode_address(address):
    response = requests.get(
        NOMINATIM_URL,
        params={
            "q": address,
            "format": "jsonv2",
            "limit": 1,
            "countrycodes": "us",
        },
        headers={"User-Agent": USER_AGENT},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    results = response.json()
    if not results:
        raise ValueError("The address was not found: " + address)
    return float(results[0]["lat"]), float(results[0]["lon"])
