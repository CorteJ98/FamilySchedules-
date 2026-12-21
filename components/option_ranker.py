"""Step 6: Option Ranker (disposable component)."""

from components.common import (
    DAY_ORDER, MAX_ACTIVITY_MINUTES, MAX_OPTIONS, MIN_ACTIVITY_MINUTES,
)


def rank_options(slots, places):
    """Keep outings that fit in a free slot; rank by play time, then travel."""
    options = []
    for slot in slots:
        for place in places:
            round_trip = 2 * place["best_minutes"]
            activity = min(slot["minutes"] - round_trip, MAX_ACTIVITY_MINUTES)
            if activity < MIN_ACTIVITY_MINUTES:
                continue
            options.append({
                "day": slot["day"],
                "slot_start": slot["start"],
                "place": place["name"],
                "place_type": place["type"],
                "mode": place["best_mode"],
                "travel_minutes": place["best_minutes"],
                "activity_minutes": activity,
            })
    options.sort(key=lambda o: (-o["activity_minutes"], o["travel_minutes"]))

    # Pick the best option for each day. Try not to repeat the same place so
    # the week has some variety; fall back to repeats if there are too few places.
    chosen, used_days, used_places = [], set(), set()
    for option in options:
        if option["day"] not in used_days and option["place"] not in used_places:
            chosen.append(option)
            used_days.add(option["day"])
            used_places.add(option["place"])
    for option in options:
        if option["day"] not in used_days:
            chosen.append(option)
            used_days.add(option["day"])
    chosen.sort(key=lambda o: DAY_ORDER.index(o["day"]))
    return chosen[:MAX_OPTIONS]
