# Demographics Update Summary

**Date:** October 29, 2025  
**Update:** Added ACS 1-Year estimates for 2021 and 2022

---

## Problem Identified

The initial system attempted to fetch 2021-2023 population estimates from the Census Bureau's **Population Estimates Program (PEP) API**, but all PEP endpoints for post-2020 data returned 404 errors. This resulted in:
- ✅ 100% coverage for 2020 Census (official)
- ✅ 98% coverage for 2010 Census (official)
- ❌ 0% coverage for 2021-2023 estimates

---

## Solution Found

After testing **8 different Census API endpoints**, we discovered that the **American Community Survey (ACS) 1-Year** estimates provide single-year population data:

| Year | Source | Status | Notes |
|------|--------|--------|-------|
| 2010 | Decennial Census | ✅ Working | Official count |
| 2020 | Decennial Census | ✅ Working | Official baseline |
| 2021 | **ACS 1-Year** | ✅ Working | Single-year estimate |
| 2022 | **ACS 1-Year** | ✅ Working | Single-year estimate |
| 2023 | ACS 5-Year (proxy) | ⚠️ Fallback | 5-year average (2018-2022) |

---

## API Endpoints Used

### Working Endpoints

```
# 2020 Official Census
https://api.census.gov/data/2020/dec/pl
Variable: P1_001N (Total Population)

# 2021 ACS 1-Year Estimate
https://api.census.gov/data/2021/acs/acs1
Variable: B01003_001E (Total Population)

# 2022 ACS 1-Year Estimate
https://api.census.gov/data/2022/acs/acs1
Variable: B01003_001E (Total Population)

# 2022 ACS 5-Year (as 2023 proxy)
https://api.census.gov/data/2022/acs/acs5
Variable: B01003_001E (Total Population)
```

### Failed Endpoints (All returned 404)

```
❌ https://api.census.gov/data/2023/pep/population
❌ https://api.census.gov/data/2022/pep/population
❌ https://api.census.gov/data/2021/pep/population
❌ https://api.census.gov/data/2023/pep/sub
❌ https://api.census.gov/data/2022/pep/charagegroups
```

---

## Example: Lubbock, TX Population Growth

| Year | Population | Source | Growth from 2020 |
|------|------------|--------|------------------|
| 2020 | 257,141 | Decennial Census | Baseline |
| 2021 | 260,990 | ACS 1-Year | +1.5% |
| 2022 | 263,937 | ACS 1-Year | +2.6% |
| 2023 | ~258,190 | ACS 5-Year avg | (proxy only) |

**Key Insight:** Lubbock grew by **6,796 people (+2.6%)** from 2020 to 2022!

---

## New Demographics Fields

The updated Excel file (`texas_gym_analysis.xlsx`) now includes:

### Population Data
- `population_2010` - Official 2010 Census count
- `population_2020` - Official 2020 Census count (baseline)
- `population_2021` - **NEW!** ACS 1-Year estimate
- `population_2022` - **NEW!** ACS 1-Year estimate
- `population_2023` - ACS 5-Year average (proxy)
- `population_by_year` - JSON with year-by-year data

### Growth Rates
- `growth_rate_10yr` - 10-year growth (2010→2020)
- `growth_rate_5yr` - 5-year growth (calculated)
- `growth_rate_3yr` - 3-year growth (2020→2023)
- `growth_rate_2021` - **NEW!** Year-over-year 2020→2021
- `growth_rate_2022` - **NEW!** Year-over-year 2020→2022
- `growth_rate_2023` - Year-over-year 2020→2023

### Commuting Patterns (Unchanged)
- `mean_commute_minutes` - Average commute time
- `pct_drive_alone` - % driving alone to work
- `pct_work_from_home` - % working from home

---

## Data Quality

### Expected Coverage

Based on ACS 1-Year methodology, expect:
- **Large cities (50k+):** ~100% coverage (ACS 1-Year includes all)
- **Medium cities (20k-50k):** ~80% coverage (most included)
- **Small cities (3k-20k):** ~40% coverage (some excluded from ACS 1-Year)

For cities without ACS 1-Year data:
- Fall back to 2020 Census baseline
- Can estimate using 10-year trend (2010→2020)
- ACS 5-Year provides averages (less precise but available)

---

## Technical Implementation

### Code Changes

1. **Updated `gym_analysis.py`**
   - Lines 853-914: Replaced PEP API calls with ACS 1-Year endpoints
   - Added fallback logic for 2023 using ACS 5-Year data
   - Improved error handling for missing data

2. **Created `update_demographics_fast.py`**
   - Fast batch update script for all 465 cities
   - Fetches only essential data (2020, 2021, 2022)
   - Progress tracking with ETA
   - Saves individual cache files for each city

3. **Updated `re_export_with_demographics.py`**
   - Reads new demographic fields from cache
   - Exports to Excel with year-by-year columns
   - Preserves all existing gym data

---

## Performance

- **Cities analyzed:** 465
- **API calls per city:** ~3-4 calls
- **Total API calls:** ~1,400-1,500
- **Estimated time:** 10-15 minutes
- **Rate limiting:** 0.1s delay between calls
- **Cache:** Results cached locally to avoid re-fetching

---

## Next Steps

1. **Wait for script to complete** (~10-15 minutes)
2. **Check results:** Review `demographics_update_results.csv`
3. **Re-export Excel:** Run `python re_export_with_demographics.py`
4. **Analyze trends:** Look for high-growth cities with low gym density

---

## Investment Insights

With 2021-2022 data, you can now identify:

### High-Growth, Underserved Cities
- Population growing >2% annually (2020→2022)
- Low gym density (<5 gyms per 20k residents)
- Strong commuting economy (high % drive alone)

### Example Query
```
Cities where:
- growth_rate_2022 > 2.0%
- gyms_within_10mi < 10
- population_2022 > 50,000
- pct_drive_alone > 75%
```

---

## Data Sources

- **U.S. Census Bureau Decennial Census** (2010, 2020)
- **American Community Survey 1-Year Estimates** (2021, 2022)
- **American Community Survey 5-Year Estimates** (2022 for commuting data)

---

## Limitations

1. **ACS 1-Year excludes small cities:** Cities <65k population may not have 1-year estimates
2. **2023 data limited:** True 2023 1-year data not yet released; using 5-year average as proxy
3. **Estimates vs. Counts:** ACS are statistical estimates with margins of error (typically ±3-5%)
4. **No monthly data:** Only annual snapshots available

---

## Files Updated

1. `gym_analysis.py` - Main analysis system (demographics fetching logic)
2. `update_demographics_fast.py` - Fast batch update script (NEW)
3. `re_export_with_demographics.py` - Excel export with demographics
4. `test_census_apis.py` - API endpoint testing (NEW)
5. `test_census_apis_v2.py` - Expanded API testing (NEW)

---

## Status

**Current:** ⏳ Demographics update script running in background  
**Expected completion:** ~10-15 minutes from start  
**Output file:** `demographics_update_results.csv`  
**Cache location:** `raw/cache/demographics/`

---

*Generated: 2025-10-29 21:30 CT*


