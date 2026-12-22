# Family Schedules

[![tests](https://github.com/CorteJ98/FamilySchedules-/actions/workflows/tests.yml/badge.svg)](https://github.com/CorteJ98/FamilySchedules-/actions/workflows/tests.yml)

A workflow that helps parents of elementary-school-aged children fit physical activity into a busy week. It reads a family's survey (home address, child's age, weekly busy times, how they can travel), finds free time, looks up nearby parks and playgrounds on OpenStreetMap, estimates travel time, ranks the best outings and writes a short, child-friendly weekly plan. A health educator reviews the plan before it is saved. It is a course project for EPID 695/895, Agentic AI in Healthcare and Public Health.

**This is a teaching prototype. It uses one made-up family. It gives no medical advice, and it has no weight or calorie goals. Do not put a real family's information in it.**

## How it works

```mermaid
flowchart TB
    family_survey_json[("family_survey.json")]:::data
    family_survey["<i>Disposable component</i><br/><b>Family survey</b><br/>Loads the survey file and checks that every field is present and every travel mode is known"]:::disposable
    survey_check{"Glue rule<br/>survey file is valid, or not"}:::decision
    address_geocoder["<i>Atomic protocol</i><br/><b>Address geocoder</b><br/>Turns the street address into latitude and longitude with OpenStreetMap Nominatim"]:::atomic
    address_check{"Glue rule<br/>address is found, or not"}:::decision
    nearby_places["<i>Atomic protocol</i><br/><b>Nearby places</b><br/>Finds parks and playgrounds near home with OpenStreetMap Overpass, or uses three backup parks if the search fails"]:::atomic
    free_time_finder["<i>Disposable component</i><br/><b>Free time finder</b><br/>Subtracts busy blocks from each day to leave free slots of 45 minutes or more"]:::disposable
    travel_time["<i>Atomic protocol</i><br/><b>Travel time</b><br/>Estimates one-way minutes to each place by each travel mode and keeps the fastest"]:::atomic
    option_ranker["<i>Disposable component</i><br/><b>Option ranker</b><br/>Keeps outings that fit a free slot and picks the best one for each day, up to five"]:::disposable
    plan_writer["<i>Disposable component</i><br/><b>Plan writer</b><br/>Writes the weekly plan with Gemma and safety instructions, or with a plain template if Gemma is unavailable or fails its checks"]:::disposable
    human_review["<b>Human review</b><br/>Shows the plan to the reviewer and asks for approval"]:::untyped
    review_choice{"Health educator replies<br/>y or n"}:::decision
    final_output["<b>Final output</b><br/>Saves the approved plan to a file"]:::untyped
    approved_plan[/"approved_plan.txt"/]:::data
    run_stops{{"Run stops"}}:::stop

    family_survey_json -- "survey answers (JSON)" --> family_survey
    family_survey -- "survey (dict)" --> survey_check
    survey_check -- "not valid · error message (str)" --> run_stops
    survey_check -- "valid · address (str)" --> address_geocoder
    survey_check -- "valid · busy blocks and latest home time (dict)" --> free_time_finder
    address_geocoder -- "home coordinates (tuple[float, float])" --> address_check
    address_check -- "not found · error message (str)" --> run_stops
    address_check -- "found · home coordinates (tuple[float, float])" --> nearby_places
    nearby_places -- "places (list[dict])" --> travel_time
    free_time_finder -- "free slots (list[dict])" --> option_ranker
    travel_time -- "places with travel times (list[dict])" --> option_ranker
    option_ranker -- "ranked outings (list[dict])" --> plan_writer
    plan_writer -- "weekly plan (str)" --> human_review
    human_review -- "plan shown to the reviewer (str)" --> review_choice
    review_choice -- "y · approved plan (str)" --> final_output
    review_choice -- "n · plan not approved, nothing saved" --> run_stops
    final_output -- "approved plan (str)" --> approved_plan

    classDef atomic fill:#1F3A5F,stroke:#1F3A5F,color:#FFFFFF
    classDef disposable fill:#DCE9F5,stroke:#5B9BD5,color:#1F3A5F
    classDef untyped fill:#FFFFFF,stroke:#6B7280,color:#1F2937
    classDef data fill:#F3F4F6,stroke:#6B7280,color:#1F2937
    classDef person fill:#FFFFFF,stroke:#1F3A5F,color:#1F3A5F
    classDef decision fill:#FFFFFF,stroke:#1F3A5F,color:#1F3A5F
    classDef stop fill:#FDECEC,stroke:#B42318,color:#7A271A
```

The workflow reads `family_survey.json`, geocodes the address, looks up nearby places and finds the family's free time. It estimates travel time, ranks the outings and writes a plan. A person reviews the plan, and only an approved plan is saved. `main.py` is only the glue that calls the components in order; the written instructions for it are in [`WORKFLOW.md`](WORKFLOW.md).

## Components

Each component is in its own file in `components/`.

| Component | File | Type | What it does |
|---|---|---|---|
| Family survey | `family_survey.py` | Disposable component | Loads the survey file and checks it |
| Address geocoder | `address_geocoder.py` | Atomic protocol (OpenStreetMap Nominatim) | Address to latitude and longitude |
| Nearby places | `nearby_places.py` | Atomic protocol (OpenStreetMap Overpass) | Finds parks and playgrounds; backup parks if the search fails |
| Free time finder | `free_time_finder.py` | Disposable component | Subtracts busy blocks to leave free slots |
| Travel time | `travel_time.py` | Atomic protocol (simplified) | Estimates travel minutes by walk, bike, transit or car |
| Option ranker | `option_ranker.py` | Disposable component | Picks the best outing for each day, up to five |
| Plan writer | `plan_writer.py` | Disposable component | Writes the plan with Gemma, or a template as the fallback |
| Human review | `human_review.py` | Human step | The reviewer approves or rejects the plan |
| Final output | `final_output.py` | Human step | Saves the approved plan |

`components/common.py` holds the settings and small helpers they share.

## Setup

You need Python 3.9 or newer. The plan writer also needs [Ollama](https://ollama.com/download) with the Gemma model; without it the workflow still runs and uses the plain template.

```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows PowerShell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

Then install the packages (versions are pinned in `requirements.txt`):

```bash
pip install -r requirements.txt
```

For the language-model plan writer, open the Ollama app and download the model once:

```bash
ollama pull gemma3:4b
```

No API key is needed.

## Running the workflow

```bash
python main.py
```

This reads `family_survey.json`, shows the proposed plan and asks you to type `y` to approve or `n` to reject it. Only an approved plan is saved, to `output/approved_plan.txt`. An internet connection is needed for the address and place lookups.

Useful options:

```bash
python main.py --auto-approve                  # skip the question (testing only)
python main.py --survey my_survey.json --out my_plan.txt
PLAN_WRITER=template python main.py            # never call a language model
```

Settings (environment variables), all optional:

| Variable | Default | Effect |
|---|---|---|
| `PLAN_WRITER` | `gemma` | `gemma` asks Gemma and falls back to the template; `template` never calls a model; `stub` uses a fixed fake model reply |
| `FS_MODEL` | `gemma3:4b` | Ollama model name |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server address |

Gemma only receives the child's age and the ranked outings, never the address or family name. Its answer must name every day, place and time and must not contain words such as weight or calories; if it does not pass, or Gemma is not running, the template is used.

**Observed with a real model:** I ran it with Gemma 3 4B on my MacBook Air through Ollama. It ran quickly and smoothly, and the plan used the language model's wording.

## Running the tests

```bash
python -m pytest -v --ignore=test_geocoder.py
```

Expected result: **68 passed**. These tests run offline in about a second. The language model and the internet are replaced by fakes, so no model or connection is needed. There are no expected-failure (xfail) tests.

The geocoder tests call the real public Nominatim server and wait 15 seconds between requests, so they take a few minutes:

```bash
python -m pytest -v test_geocoder.py
```

Expected result: **14 passed**. They can fail from rate limiting or a temporary outage, not just from a real bug.

GitHub Actions runs the offline tests on every push and pull request. Every Monday, and when started by hand, it also runs the live geocoder tests and the full workflow (with `PLAN_WRITER=template`, because the GitHub runner has no language model).

## Known limitations

- U.S. street addresses only, and English only.
- It was tested with one made-up family. It has not been checked across neighborhoods, languages, reading levels or screen readers.
- The place search and the geocoder are free public servers. They can be slow, rate-limited or down; the tests can fail for that reason.
- If the place search fails, three fixed backup parks near the sample address are used and the plan does not say so.
- Travel time is an estimate from straight-line distance, not a route.
- The reviewer can only approve or reject the plan, not edit it. They see only the plan text.
- Gemma's wording can differ from run to run, even with the same input.
- It is not medical advice and does not replace a doctor's advice for a child.

## Citations

- OpenStreetMap Nominatim Search API, manual version 5.3.3: https://nominatim.org/release-docs/latest/api/Search/
- OpenStreetMap Overpass API: https://wiki.openstreetmap.org/wiki/Overpass_API
- Map data © OpenStreetMap contributors, available under the Open Database License: https://www.openstreetmap.org/copyright
- Gemma Team, Google DeepMind (2025). Gemma 3 technical report. arXiv:2503.19786
- Ollama: https://ollama.com
