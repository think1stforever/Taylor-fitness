# Taylor Fitness — Texas Gym Market & Investment Analysis

Geospatial market-intelligence and demographic-forecasting pipeline for identifying underserved, high-growth fitness expansion markets across Texas (**406 qualifying cities/CDPs**, **19,576 gym locations**, **46 peer cohorts**).

Combines **U.S. Census Bureau** decennial/ACS demographics, **HERE Places & Geocoding APIs** (with OpenStreetMap Overpass and Foursquare fallbacks), coastal-proximity filtering, multi-radius competitor density analysis (`3`, `5`, `10`, and `20` miles), cohort-based population projections (`2024`–`2032`), and composite market-opportunity scoring into verified Excel workbooks.

---

## Architecture & Pipeline

```mermaid
flowchart LR
    CENSUS["U.S. Census APIs<br/>2010 SF1 · 2020 PL<br/>ACS 1-Yr & 5-Yr Commuting"] --> PIPE["GymAnalysisSystem<br/>(gym_analysis.py)"]
    GEO["HERE Geocoding +<br/>Census Gazetteer & ZIP Lookup"] --> PIPE
    PLACES["HERE Discover API<br/>(11 Fitness Search Terms)<br/>+ OSM Overpass / Foursquare"] --> PIPE

    PIPE -->|"Coast Filter >= 60 mi<br/>Multi-Radius 3/5/10/20 mi"| BASE["texas_gym_analysis.xlsx<br/>towns_summary (406) · gyms (19,576)"]
    PIPE --> CACHE["raw/ Cache & manifest.json"]

    BASE --> PROJ["PopulationProjector &<br/>Insights Scoring (archive/)"]
    PROJ --> FINAL["texas_gym_analysis_with_projections.xlsx<br/>6 Sheets · Forecasts & TOP_25 Rankings"]

    BASE --> VER["Verification Suites<br/>final_complete_verification.py<br/>comprehensive_verification.py"]
```

---

## Key Capabilities

1. **Qualified Texas Market Filtering (`gym_analysis.py`)**
   - Queries the **2020 Decennial Census PL API** (`state:48`) for Texas places within the configured population window (`3,000`–`250,000`).
   - Computes Haversine distance to a 10-point Texas Gulf Coast reference curve (Brownsville to Sabine Pass) and excludes coastal markets within `60` straight-line miles, while recording reference drive times (OpenRouteService when configured, or road-factor distance estimate).

2. **Multi-Stage Coordinate Grounding & Audit Logs**
   - Geocodes municipal centers using the **HERE Geocoding API** with ZIP code disambiguation (`texas_cities_zip_codes_complete.json`) and Nominatim fallback.
   - Tracks coordinate reconciliations across FIPS-matched **Census Gazetteer** updates ([`census_coordinate_fixes_log.csv`](Tayor%20Fitness/census_coordinate_fixes_log.csv), 57 entries) and gym-centroid adjustments ([`coordinate_fixes_final.csv`](Tayor%20Fitness/coordinate_fixes_final.csv), 16 entries).

3. **Multi-Radius Competitor Density & Metadata Extraction**
   - Queries **HERE Discover API** within a `20`-mile Haversine radius across 11 fitness search terms (`gym`, `fitness center`, `crossfit`, `24 hour fitness`, `anytime fitness`, `planet fitness`, `gold gym`, `la fitness`, `ymca`, `workout`, `health club`), deduplicates by coordinates, and aggregates counts at **`3`**, **`5`**, **`10`**, and **`20`** miles.
   - Extracts categories, chains, opening hours, phone numbers, and keyword flags (`gym`, `crossfit`, `strength`, `athletic`, etc.), with **OpenStreetMap Overpass** (server-rotating batch queries) and **Foursquare Places** fallback implementations also included in `GymAnalysisSystem`.

4. **Demographic Trends & Cohort Population Projections (`archive/population_projections.py`)**
   - Enriches cities with 2010/2020 Census counts, 2011–2019 PEP / 2021–2022 ACS 1-year estimates, 10-year/5-year/3-year/YoY growth rates, and ACS 5-year commuting patterns (`mean_commute_minutes`, `pct_drive_alone`, `pct_work_from_home`).
   - Classifies **393 cities** by data tier (`34` full 2020–2022 trend, `1` partial, `358` 2010–2020 historical) and groups cities into **46 peer cohorts** (`population_size × growth_bucket × Texas latitude zone`) to generate `2024`, `2025`, `2027`, and `2032` projections with `68%`/`95%` time-decay confidence intervals and `2027` best/base/worst scenarios (`1.5×` / `1.0×` / `0.5×` growth rate).

5. **Composite Investment Scoring & Data Verification**
   - Ranks qualifying cities (`population >= 5,000`, `num_all_gyms > 0`) by people-per-gym, 10-year population growth, and a composite normalized **Investment Score**:
     `0.40 × underserved_score + 0.30 × growth_score + 0.30 × population_score`.
   - Includes automated validation scripts verifying Texas bounding boxes, population filters, coast-distance criteria, and `<= 20`-mile Haversine assignments for every city and gym record.

---

## Verified Dataset Coverage

| Artifact | Scope & Contents | Verified Metrics |
|---|---|---|
| [`texas_gym_analysis.xlsx`](Tayor%20Fitness/texas_gym_analysis.xlsx) | `towns_summary` (30 cols) · `gyms` (23 cols) | **406** cities (`3,002`–`246,018` pop; `60.1`–`622.9` mi from coast) · **19,576** gyms across **363** cities (`43` cities with `0` gyms within 20 mi) |
| [`texas_gym_analysis_with_projections.xlsx`](Tayor%20Fitness/texas_gym_analysis_with_projections.xlsx) | `towns_with_projections` · `projections_only` · `cohort_statistics` · `TOP_25_Underserved` · `TOP_25_Fastest_Growing` · `TOP_25_Best_Opportunities` | **406** towns merged · **393** projected cities · **46** peer cohorts · Top 25 rankings across 3 investment lenses |
| [`final_complete_verification.py`](Tayor%20Fitness/final_complete_verification.py) | Exhaustive verification over all cities & gyms | **406/406** cities & **19,576/19,576** gyms pass bounds, population, coast, and `<= 20`-mi radius checks (`0` issues) |

---

## Repository Layout

> Note: The core working directory retains its original folder name (`Tayor Fitness/`) to keep relative scripts, caches, and config paths intact.

```text
Taylor-fitness/
├── .gitignore
├── README.md
└── Tayor Fitness/
    ├── gym_analysis.py                          # Main Census + HERE + geospatial pipeline
    ├── config.json.example                      # Template for API endpoints, keys, and market filters
    ├── requirements.txt                         # Python dependencies (pandas, geopandas, shapely, openpyxl, etc.)
    ├── comprehensive_verification.py            # 50-city / 250-gym regional & distance audit
    ├── final_complete_verification.py           # Full-dataset verification across all 406 cities & 19,576 gyms
    ├── cleanup_and_archive.py                   # Workspace organization utility
    ├── texas_gym_analysis.xlsx                  # Base city & gym inventory workbook
    ├── texas_gym_analysis_with_projections.xlsx # Forecasts, peer cohorts, and TOP_25 ranking sheets
    ├── texas_cities_zip_codes.json              # City-to-ZIP disambiguation lookup
    ├── texas_cities_zip_codes_complete.json     # Extended Texas city ZIP lookup
    ├── census_coordinate_fixes_log.csv          # 57 Census Gazetteer FIPS coordinate reconciliations
    ├── coordinate_fixes_final.csv               # 16 gym-centroid coordinate corrections
    ├── raw/                                     # Cached Census, geocoding, HERE/Overpass, coast & route JSONs + manifest.json
    └── archive/                                 # Projection, insights, visualization, and historical audit scripts/reports
```

---

## Quickstart

### Prerequisites
- **Python 3.10+**
- Dependencies listed in [`Tayor Fitness/requirements.txt`](Tayor%20Fitness/requirements.txt) (`requests`, `pandas`, `geopandas`, `shapely`, `overpy`, `openrouteservice`, `openpyxl`, `numpy`, `pyproj`, `fiona`)

### 1. Install Dependencies
```bash
cd "Tayor Fitness"
pip install -r requirements.txt
```

### 2. Verify Existing Datasets (Offline)
Run both verification scripts against the included Excel workbooks:
```bash
python final_complete_verification.py
python comprehensive_verification.py
```

### 3. Re-Run Pipeline or Refresh API Cache
1. Copy [`Tayor Fitness/config.json.example`](Tayor%20Fitness/config.json.example) to `Tayor Fitness/config.json` (gitignored) and add your own `HERE_API_KEY` (plus optional `CENSUS_API_KEY`, `ORS_API_KEY`, and `FOURSQUARE_API_KEY`) and filter parameters (`min_population`, `max_population`, `gym_radius_miles`, `min_miles_from_coast`).
2. Run the collection and export pipeline (reuses cached JSON files under `raw/` when present):
   ```bash
   python gym_analysis.py
   ```
3. To regenerate cohort projections and `TOP_25_*` insight sheets from the base workbook, run the archived projection/insights scripts (`archive/population_projections.py`, `archive/add_insights_sheets.py`) from the `Tayor Fitness/` working directory after placing the required intermediate demographics CSV in place.
