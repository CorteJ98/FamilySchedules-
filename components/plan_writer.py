"""Step 7: Plan Writer (plain template for now; a language model can replace it)."""

from components.common import DAY_NAMES, to_hhmm, to_minutes


def write_plan(survey, options):
    age = survey["child_age"]
    lines = ["WEEKLY ACTIVITY PLAN", "For: %s" % survey.get("family_name", "Family"), ""]
    if not options:
        lines.append("We could not find an outing that fits this week's free time.")
        return "\n".join(lines)

    lines.append("Hi! Here are some fun ways to get moving this week.")
    lines.append("")
    for option in options:
        start = to_minutes(option["slot_start"]) + option["travel_minutes"]
        end = start + option["activity_minutes"]
        verb = {"walk": "Walk", "bike": "Bike", "transit": "Take the bus or train",
                "car": "Drive"}.get(option["mode"], "Go")
        lines.append("%s: Play at %s (%s)" % (
            DAY_NAMES[option["day"]], option["place"], option["place_type"]))
        unit = "minute" if option["travel_minutes"] == 1 else "minutes"
        lines.append("  %s there (about %d %s)." % (verb, option["travel_minutes"], unit))
        lines.append("  Play from %s to %s (%d minutes)." % (
            to_hhmm(start), to_hhmm(end), option["activity_minutes"]))
        lines.append("")
    if age <= 10:
        lines.append("Remember: always go with a grown-up you trust.")
    lines.append("Have fun and drink water!")
    return "\n".join(lines)
