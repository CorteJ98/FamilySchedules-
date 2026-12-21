"""Offline unit tests for the Travel-Time Calculator."""

from components.travel_time import add_travel_times

HOME_LAT, HOME_LON = 40.7484, -73.9857


def place_at(lat_offset):
    """A place straight north of home (0.009 degrees is about 1 km)."""
    return {"name": "Test Place", "type": "park",
            "lat": HOME_LAT + lat_offset, "lon": HOME_LON}


def test_a_place_at_home_takes_at_least_one_minute():
    places = add_travel_times(HOME_LAT, HOME_LON, [place_at(0)], ["walk"])

    assert places[0]["best_minutes"] == 1


def test_walking_and_biking_times_for_about_one_km():
    places = add_travel_times(HOME_LAT, HOME_LON, [place_at(0.009)], ["walk", "bike"])

    # about 1 km x 1.3 detour: walking 16 minutes, biking 6 minutes
    assert places[0]["travel_minutes"] == {"walk": 16, "bike": 6}


def test_picks_the_fastest_allowed_mode():
    places = add_travel_times(HOME_LAT, HOME_LON, [place_at(0.009)], ["walk", "bike"])

    assert places[0]["best_mode"] == "bike"
    assert places[0]["best_minutes"] == 6


def test_only_uses_the_modes_the_family_allows():
    places = add_travel_times(HOME_LAT, HOME_LON, [place_at(0.009)], ["walk"])

    assert list(places[0]["travel_minutes"].keys()) == ["walk"]
    assert places[0]["best_mode"] == "walk"


def test_farther_places_take_longer():
    near, far = place_at(0.005), place_at(0.02)

    places = add_travel_times(HOME_LAT, HOME_LON, [near, far], ["walk"])

    assert places[0]["best_minutes"] < places[1]["best_minutes"]


def test_handles_an_empty_list_of_places():
    assert add_travel_times(HOME_LAT, HOME_LON, [], ["walk"]) == []
