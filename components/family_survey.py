"""Step 1: Family Survey Form (input)."""

import json

from components.common import SPEEDS_KMH


def load_family_survey(path):
    with open(path, "r", encoding="utf-8") as f:
        survey = json.load(f)
    needed = ["address", "child_age", "travel_modes", "latest_home_time", "busy_blocks"]
    missing = [key for key in needed if key not in survey]
    if missing:
        raise ValueError("Survey file is missing: " + ", ".join(missing))
    for mode in survey["travel_modes"]:
        if mode not in SPEEDS_KMH:
            raise ValueError("Unknown travel mode: %s" % mode)
    return survey
