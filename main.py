"""
Workflow: "Fitting Physical Activities into Family Schedules".

Run it with one command:
    python main.py

This file is only the glue: it calls one component per step, in order.
Each component lives in its own file in the components/ folder.
It uses ONE made-up family (family_survey.json). Do not put a real
family's information in here.
"""

import argparse

from components.address_geocoder import geocode_address
from components.family_survey import load_family_survey
from components.final_output import save_final_plan
from components.free_time_finder import find_free_slots
from components.human_review import human_review
from components.nearby_places import find_nearby_places
from components.option_ranker import rank_options
from components.plan_writer import write_plan
from components.travel_time import add_travel_times


def main():
    parser = argparse.ArgumentParser(description="Family activity planner (rough draft).")
    parser.add_argument("--survey", default="family_survey.json", help="survey JSON file")
    parser.add_argument("--out", default="output/approved_plan.txt", help="where to save the plan")
    parser.add_argument("--auto-approve", action="store_true",
                        help="skip the question and approve (for testing only)")
    args = parser.parse_args()

    print("1. Reading the family survey...")
    survey = load_family_survey(args.survey)

    print("2. Finding the home location (Address Geocoder)...")
    home_lat, home_lon = geocode_address(survey["address"])
    print("   Home is at %.5f, %.5f" % (home_lat, home_lon))

    print("3. Looking for parks and playgrounds nearby (Nearby Places Lookup)...")
    places = find_nearby_places(home_lat, home_lon)
    print("   Found %d places" % len(places))

    print("4. Finding free time (Free-Time Finder)...")
    slots = find_free_slots(survey["busy_blocks"], survey["latest_home_time"])
    print("   Found %d free slots" % len(slots))

    print("5. Estimating travel time (Travel-Time Calculator)...")
    places = add_travel_times(home_lat, home_lon, places, survey["travel_modes"])

    print("6. Ranking options (Option Ranker)...")
    options = rank_options(slots, places)
    print("   Kept %d options" % len(options))

    print("7. Writing the plan (Plan Writer)...")
    plan_text = write_plan(survey, options)

    print("8. Human review...")
    approved = human_review(plan_text, args.auto_approve)

    if approved:
        print("9. Saving the approved plan (Final Output)...")
        save_final_plan(plan_text, args.out)
        print("Done. Plan saved to %s" % args.out)
    else:
        print("Plan not approved, so nothing was saved.")


if __name__ == "__main__":
    main()
