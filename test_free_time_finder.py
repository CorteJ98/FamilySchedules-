"""More offline unit tests for the Free-Time Finder."""

from components.free_time_finder import find_free_slots


def monday(slots):
    return [(s["start"], s["end"], s["minutes"]) for s in slots if s["day"] == "Mon"]


def test_a_day_with_no_busy_blocks_is_free_all_day():
    assert monday(find_free_slots({}, "19:00")) == [("08:00", "19:00", 660)]


def test_gaps_shorter_than_45_minutes_are_ignored():
    busy = {"Mon": [["08:00", "09:00"], ["09:30", "19:00"]]}   # a 30-minute gap

    assert monday(find_free_slots(busy, "19:00")) == []


def test_overlapping_busy_blocks_do_not_create_a_gap():
    busy = {"Mon": [["09:00", "12:00"], ["10:00", "11:00"]]}

    assert monday(find_free_slots(busy, "13:00")) == [
        ("08:00", "09:00", 60), ("12:00", "13:00", 60)]


def test_busy_blocks_in_any_order_give_the_same_result():
    in_order = {"Mon": [["09:00", "10:00"], ["12:00", "13:00"]]}
    reversed_ = {"Mon": [["12:00", "13:00"], ["09:00", "10:00"]]}

    assert find_free_slots(in_order, "15:00") == find_free_slots(reversed_, "15:00")


def test_a_day_that_is_busy_until_bedtime_has_no_free_time():
    busy = {"Mon": [["07:30", "19:00"]]}

    assert monday(find_free_slots(busy, "19:00")) == []
