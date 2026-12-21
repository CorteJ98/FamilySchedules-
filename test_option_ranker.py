"""Offline unit tests for the Option Ranker."""

from components.option_ranker import rank_options


def slot(day, minutes, start="15:30"):
    return {"day": day, "start": start, "end": "19:00", "minutes": minutes}


def place(name, best_minutes=5, mode="walk"):
    return {"name": name, "type": "park", "best_minutes": best_minutes,
            "best_mode": mode}


def test_no_free_slots_gives_no_options():
    assert rank_options([], [place("A")]) == []


def test_no_places_gives_no_options():
    assert rank_options([slot("Mon", 120)], []) == []


def test_activity_time_is_the_slot_minus_the_round_trip():
    options = rank_options([slot("Mon", 50)], [place("A", best_minutes=10)])

    assert options[0]["activity_minutes"] == 30   # 50 - 2 x 10


def test_activity_is_capped_at_60_minutes():
    options = rank_options([slot("Mon", 240)], [place("A")])

    assert options[0]["activity_minutes"] == 60


def test_skips_outings_with_less_than_20_minutes_of_play():
    # 45-minute slot, 15 minutes each way leaves only 15 minutes to play
    options = rank_options([slot("Mon", 45)], [place("A", best_minutes=15)])

    assert options == []


def test_keeps_only_one_outing_per_day():
    options = rank_options([slot("Mon", 120), slot("Mon", 90, start="17:00")],
                           [place("A"), place("B")])

    assert [o["day"] for o in options] == ["Mon"]


def test_picks_the_longest_play_time_for_a_day():
    options = rank_options([slot("Mon", 40), slot("Mon", 90, start="17:00")],
                           [place("A")])

    assert options[0]["slot_start"] == "17:00"


def test_tries_to_use_different_places_on_different_days():
    options = rank_options([slot("Mon", 120), slot("Tue", 120)],
                           [place("Near", best_minutes=2), place("Far", best_minutes=8)])

    assert {o["place"] for o in options} == {"Near", "Far"}


def test_repeats_a_place_when_there_are_too_few_places():
    options = rank_options([slot("Mon", 120), slot("Tue", 120)], [place("Only")])

    assert [o["place"] for o in options] == ["Only", "Only"]


def test_options_come_back_in_day_order():
    options = rank_options([slot("Wed", 120), slot("Mon", 120)],
                           [place("A"), place("B")])

    assert [o["day"] for o in options] == ["Mon", "Wed"]


def test_no_more_than_five_outings_in_the_plan():
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    options = rank_options([slot(d, 120) for d in days],
                           [place("A"), place("B"), place("C")])

    assert len(options) == 5
