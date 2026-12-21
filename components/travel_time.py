"""Step 5: Travel-Time Calculator (simplified for the draft)."""

from components.common import DETOUR_FACTOR, SPEEDS_KMH, distance_km


def add_travel_times(home_lat, home_lon, places, travel_modes):
    """Estimate one-way minutes by each allowed mode and keep the fastest."""
    for place in places:
        km = distance_km(home_lat, home_lon, place["lat"], place["lon"]) * DETOUR_FACTOR
        by_mode = {}
        for mode in travel_modes:
            by_mode[mode] = max(1, int(round(km / SPEEDS_KMH[mode] * 60)))
        best_mode = min(by_mode, key=by_mode.get)
        place["travel_minutes"] = by_mode
        place["best_mode"] = best_mode
        place["best_minutes"] = by_mode[best_mode]
    return places
