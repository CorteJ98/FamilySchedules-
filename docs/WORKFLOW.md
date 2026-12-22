# Family Schedules Workflow (`WORKFLOW.md`)
s


## 1. Overview

This workflow reads synthetic family survey data, geocodes the family's street address via OpenStreetMap Nominatim, looks up nearby parks/playgrounds/pitches via OpenStreetMap Overpass (with fallback sample places), finds available free time slots across the week, estimates travel times for allowed transportation modes, ranks candidate outings, generates a weekly activity plan, asks for human approval (or auto-approves), and saves the approved plan to disk.



An active internet connection is required for address geocoding and nearby-place lookups.



## 2. Setup

1. Clone the repository and move into the project directory:

   ```bash

   git clone <repository-url>

   cd FamilySchedules-

   ```

2. Create and activate a virtual environment:

   ```bash

   python3 -m venv .venv

   source .venv/bin/activate        # Windows: .venv\Scripts\activate

   ```

3. Install dependencies from `requirements.txt` (`requests==2.32.5` and `pytest==8.4.2`):

   ```bash

   pip install -r requirements.txt

   ```



## 3. Inputs, Outputs, and Changing Program Output

- **Default input file:** `family_survey.json` (must contain synthetic data only; do not put real family information in it). Expected fields in `main.py`:

  - `address` *(required)*: U.S. street address string (e.g., `"350 5th Avenue, New York, NY 10118"`).

  - `child_age` *(required)*: Number/integer age; if `<= 10`, the plan includes a reminder to go with a trusted grown-up.

  - `travel_modes` *(required)*: List of allowed modes from `"walk"`, `"bike"`, `"transit"`, `"car"` (mapped in `SPEEDS_KMH` to `4.8`, `14.0`, `20.0`, and `30.0` km/h).

  - `latest_home_time` *(required)*: `"HH:MM"` string setting the end of the planning day (`DAY_START` is `"08:00"`).

  - `busy_blocks` *(required)*: Dictionary keyed by `"Mon"`–`"Sun"`, where each value is a list of `["HH:MM", "HH:MM"]` busy intervals.

  - `family_name` *(optional)*: String label for the plan header (defaults to `"Family"`).

- **Default output path:** `output/approved_plan.txt` (parent directories are created automatically when saving an approved plan; `output/` is ignored in `.gitignore`).

- **How to change outputs:**

  - Edit `family_survey.json` or pass `--survey` and `--out` on the command line.

  - Changing planning constants or backup locations—such as `SEARCH_RADIUS_M` (`1500`), `MIN_SLOT_MINUTES` (`45`), `MIN_ACTIVITY_MINUTES` (`20`), `MAX_ACTIVITY_MINUTES` (`60`), `MAX_OPTIONS` (`5`), `SPEEDS_KMH`, `DETOUR_FACTOR` (`1.3`), or `BACKUP_PLACES` (`Bryant Park`, `Madison Square Park`, `Greeley Square`)—requires editing `main.py`.



## 4. Running the Workflow

Run from the repository root:



- **Standard interactive run:**

  ```bash

  python main.py

  ```

  Prints the proposed plan and prompts: `Approve this plan? Type y for yes or n for no:`. Entering `y` or `yes` (case-insensitive) saves the plan; anything else rejects it without writing the output file.



- **Non-interactive auto-approve run:**

  ```bash

  python main.py --auto-approve

  ```

  Skips the interactive approval prompt and automatically approves and saves the plan.



- **Custom survey and output file paths:**

  ```bash

  python main.py --survey path/to/survey.json --out path/to/plan.txt

  ```



## 5. Step-by-Step Workflow (`main.py` & `docs/wire_diagram.png`)

1. **Family Survey Form (`load_family_survey` — Disposable Component):** Reads the survey JSON file, verifies required keys are present, and verifies that each mode in `travel_modes` is in `SPEEDS_KMH`.

2. **Address Geocoder (`geocode_address` — Atomic Protocol: OpenStreetMap Nominatim):** Sends `GET https://nominatim.openstreetmap.org/search` with `q=<address>`, `format=jsonv2`, `limit=1`, `countrycodes=us`, `User-Agent: FamilySchedulesCourseProject/0.1 (student project)`, and `timeout=30` (`REQUEST_TIMEOUT = 30`). Raises an error if no match is returned; otherwise returns `(float(lat), float(lon))` from the top match.

   - *Difference from `README.md` request note:* `README.md` mentions a 20-second timeout and `addressdetails=1`, whereas `main.py` uses `REQUEST_TIMEOUT = 30` and omits `addressdetails`.

3. **Nearby Places Lookup (`find_nearby_places` — Atomic Protocol: OpenStreetMap Overpass):** Builds an Overpass query for named `park`, `playground`, or `pitch` features within `1500` meters (`SEARCH_RADIUS_M`) of `(lat, lon)` (`[out:json][timeout:25];nwr["leisure"~"^(park|playground|pitch)$"]["name"](around:1500,<lat>,<lon>);out center 40;`) and tries `OVERPASS_URLS` (`https://overpass-api.de/api/interpreter`, `https://overpass.kumi.systems/api/interpreter`, `https://overpass.private.coffee/api/interpreter`) in order with `timeout=30`. Deduplicates named places with coordinates and returns up to `15` places. If all Overpass servers fail or return no usable places, falls back to `BACKUP_PLACES` (`Bryant Park`, `Madison Square Park`, `Greeley Square`).

4. **Free-Time Finder (`find_free_slots` — Disposable Component):** For each day from `"Mon"` to `"Sun"`, subtracts sorted `busy_blocks` from `08:00` (`DAY_START`) up to `latest_home_time` and keeps gaps of at least `45` minutes (`MIN_SLOT_MINUTES`).

5. **Travel-Time Calculator (`add_travel_times` — Atomic Protocol in wire diagram; simplified local draft in `main.py`):** Computes straight-line haversine distance (`6371.0` km radius), multiplies by `DETOUR_FACTOR` (`1.3`), calculates one-way travel minutes (`max(1, round(km / speed * 60))`) for each allowed mode, and records `best_mode` and `best_minutes`.

6. **Option Ranker (`rank_options` — Disposable Component):** Evaluates `(slot, place)` pairs with round-trip time `2 * best_minutes` and play time `min(slot_minutes - round_trip, 60)` (`MAX_ACTIVITY_MINUTES`), keeping options with at least `20` play minutes (`MIN_ACTIVITY_MINUTES`). Sorts by `(-activity_minutes, travel_minutes)`, picks at most one option per day (first prioritizing distinct places across days, then filling remaining days), sorts by day order (`Mon`–`Sun`), and caps at `5` options (`MAX_OPTIONS`).

7. **Plan Writer (`write_plan` — Disposable Component; plain string template in `main.py`, language model in `docs/wire_diagram.png`):** Formats the weekly plan text with travel verb, travel minutes, play time window (`slot_start + travel_minutes` for `activity_minutes`), and a trusted-adult note when `child_age <= 10`.

8. **Human Review (`human_review` — Human Step):** Displays the formatted plan framed by `=` lines and checks approval via `--auto-approve` or interactive `y`/`yes` input (`docs/wire_diagram.png` notes a teacher or health educator approves or edits the plan).

9. **Final Output (`save_final_plan` — Human Step):** When approved, creates parent directories if needed and writes `plan_text + "\n"` to `output/approved_plan.txt` (or the path passed to `--out`).



## 6. Running Tests

Run the full test suite locally with:

```bash

python -m pytest -v

```

- `test_main.py` runs **3 offline unit tests** covering free-slot calculation, haversine distance, and plan formatting.

- `test_address_geocoder_openstreetmap_nominatim_public_search_api_free_form_query.py` runs **14 live Nominatim API tests** (`REQUEST_TIMEOUT = 20`, `MIN_REQUEST_INTERVAL = 15.0`, `addressdetails=1`) and can be affected by shared public server rate limiting or temporary outages.

- `[UNCONFIRMED: exact trigger/step configuration in .github/workflows/tests.yml.]`