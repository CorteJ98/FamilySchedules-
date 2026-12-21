"""Step 4: Free-Time Finder (disposable component)."""

from components.common import (
    DAY_ORDER, DAY_START, MIN_SLOT_MINUTES, to_hhmm, to_minutes,
)


def find_free_slots(busy_blocks, latest_home_time):
    """Subtract busy blocks from each day to leave free time slots."""
    slots = []
    day_end = to_minutes(latest_home_time)
    for day in DAY_ORDER:
        cursor = to_minutes(DAY_START)
        blocks = sorted(
            (to_minutes(start), to_minutes(end))
            for start, end in busy_blocks.get(day, [])
        )
        gaps = []
        for start, end in blocks:
            if start > cursor:
                gaps.append((cursor, min(start, day_end)))
            cursor = max(cursor, end)
        if cursor < day_end:
            gaps.append((cursor, day_end))
        for start, end in gaps:
            minutes = end - start
            if minutes >= MIN_SLOT_MINUTES:
                slots.append({"day": day, "start": to_hhmm(start),
                              "end": to_hhmm(end), "minutes": minutes})
    return slots
