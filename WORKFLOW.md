# Instructions for a coding agent

You are writing the glue for the workflow "Fitting Physical Activities into Family Schedules". The components already exist in the `components/` folder and are tested. Do not rewrite them or add new ones.

## What to write

Write one file, `main.py`, in the top level of this repository. It calls the components in order and does nothing else. It must run with one command: `python main.py`.

## Rules

1. `main.py` contains only the function `main()` and the imports it needs. Every step is one call to a component.
2. The only data the workflow uses is `family_survey.json`. It is a made-up family. Never use or add real family information.
3. Command-line options: `--survey` (survey file, default `family_survey.json`), `--out` (where to save the plan, default `output/approved_plan.txt`) and `--auto-approve` (skip the reviewer's question, for testing only).
4. Print one numbered line for each step before the step runs (for example `2. Finding the home location (Address Geocoder)...`).
5. Do not catch errors raised by the components. If a component raises an error, the run stops.
6. Save the plan only if the reviewer approves it. If the reviewer does not approve, print `Plan not approved, so nothing was saved.` and stop.
7. Settings are read from environment variables inside the components, not in `main.py`: `PLAN_WRITER` (`gemma`, `template` or `stub`; default `gemma`), `FS_MODEL` (default `gemma3:4b`) and `OLLAMA_HOST` (default `http://localhost:11434`).

## Types

- **Atomic protocols** (cited, reusable tools): Address geocoder, Nearby places, Travel time.
- **Disposable components** (written for this workflow): Family survey, Free time finder, Option ranker, Plan writer.
- **Human steps** (neither type): Human review, Final output.

## Components

Each is a function in its own file. Import it as `from components.<file> import <function>`.

| Component | File and function | Type | Input | Output |
|---|---|---|---|---|
| Family survey | `family_survey.py`, `load_family_survey(path)` | Disposable | path to the survey JSON file | `survey` (dict) with `address`, `child_age`, `travel_modes`, `latest_home_time`, `busy_blocks`; raises `ValueError` if a field is missing or a travel mode is unknown |
| Address geocoder | `address_geocoder.py`, `geocode_address(address)` | Atomic protocol: OpenStreetMap Nominatim search | street address (str) | `(lat, lon)` as two floats; raises `ValueError` if the address is not found |
| Nearby places | `nearby_places.py`, `find_nearby_places(lat, lon)` | Atomic protocol: OpenStreetMap Overpass search | `lat`, `lon` | list of places (dicts with `name`, `type`, `lat`, `lon`), at most 15. Tries three servers in order. If all fail, or no usable places come back, it prints a warning and returns three fixed backup parks instead |
| Free time finder | `free_time_finder.py`, `find_free_slots(busy_blocks, latest_home_time)` | Disposable | `survey["busy_blocks"]`, `survey["latest_home_time"]` | list of free slots (dicts with `day`, `start`, `end`, `minutes`), 45 minutes or longer |
| Travel time | `travel_time.py`, `add_travel_times(lat, lon, places, travel_modes)` | Atomic protocol (simplified: straight-line distance, a 1.3 detour factor and a fixed speed for each travel mode) | home `lat`, `lon`, the places, `survey["travel_modes"]` | the same places, each with `travel_minutes`, `best_mode` and `best_minutes` |
| Option ranker | `option_ranker.py`, `rank_options(slots, places)` | Disposable | free slots, places with travel times | list of at most 5 outings (dicts), one per day, in day order |
| Plan writer | `plan_writer.py`, `write_plan(survey, options)` | Disposable | `survey`, ranked outings | plan text (str). With `PLAN_WRITER=gemma` it asks Gemma (a language model on this computer, through Ollama) using only the child's age and the outings plus safety instructions, and checks the answer. If Gemma is not running or the answer fails the checks twice, it uses a plain template. With `template` it never calls a model |
| Human review | `human_review.py`, `human_review(plan_text, auto_approve)` | Human step | plan text, the `--auto-approve` flag | `True` or `False`. Shows the plan and asks the reviewer to type `y` or `n`; with `--auto-approve` it returns `True` without asking |
| Final output | `final_output.py`, `save_final_plan(plan_text, path)` | Human step | plan text, output path | writes the plan to the file at `path` and creates the folder if needed |

## Steps, in order

1. Print `1. Reading the family survey...`. Call `load_family_survey(args.survey)`. If it raises an error, the run stops.
2. Print `2. Finding the home location (Address Geocoder)...`. Call `geocode_address(survey["address"])` to get `home_lat, home_lon`. If it raises an error, the run stops. Print the coordinates.
3. Print `3. Looking for parks and playgrounds nearby (Nearby Places Lookup)...`. Call `find_nearby_places(home_lat, home_lon)`. Print how many places were found.
4. Print `4. Finding free time (Free-Time Finder)...`. Call `find_free_slots(survey["busy_blocks"], survey["latest_home_time"])`. Print how many slots were found.
5. Print `5. Estimating travel time (Travel-Time Calculator)...`. Call `add_travel_times(home_lat, home_lon, places, survey["travel_modes"])`.
6. Print `6. Ranking options (Option Ranker)...`. Call `rank_options(slots, places)`. Print how many options were kept.
7. Print `7. Writing the plan (Plan Writer)...`. Call `write_plan(survey, options)`.
8. Print `8. Human review...`. Call `human_review(plan_text, args.auto_approve)`.
9. If the reviewer approved: print `9. Saving the approved plan (Final Output)...`, call `save_final_plan(plan_text, args.out)` and print `Done. Plan saved to <path>`. If not approved: print `Plan not approved, so nothing was saved.` and stop.

## Check that it works

Run the offline tests, then the whole workflow without a language model:

```
python -m pytest -v --ignore=test_geocoder.py
PLAN_WRITER=template python main.py --auto-approve
```

The tests must all pass. The workflow must print the nine numbered steps, the weekly plan between two lines of `=` signs, and end with `Done. Plan saved to output/approved_plan.txt`. This needs an internet connection for steps 2 and 3. If the place search servers are down, step 3 prints a warning and uses the backup places, and the run still finishes.
