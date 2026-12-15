# CRITICAL GEOCODING ISSUE - Data Integrity Problem

**Date:** October 30, 2025  
**Severity:** 🚨 **CRITICAL** - 33% of dataset affected  
**Status:** ⚠️ **REQUIRES IMMEDIATE FIX**

---

## Executive Summary

**127 out of 385 cities (33%) have incorrect geographic coordinates**, causing them to search for gyms in the wrong locations and misattribute gyms to the wrong cities.

### Example Case

**"San Diego city"** in the dataset:
- **Has coordinates:** 26.3629, -98.7818
- **These are actually:** Rio Grande City coordinates
- **Should be:** ~27.76, -98.24 (actual San Diego, TX)
- **Error distance:** 102 miles

**Result:** All gyms found by "San Diego" are actually Rio Grande City gyms.

---

## Scope of Impact

| Metric | Count | Percentage |
|--------|-------|------------|
| **Total Cities** | 385 | 100% |
| **Geocoding Errors** | 127 | **33%** |
| **Correct** | 258 | 67% |

### Top Affected Cities

| City | Coordinates Point To | Gyms Affected | Error Type |
|------|---------------------|---------------|------------|
| Alamo city | San Antonio | 122 | Wrong city |
| Terrell Hills city | San Antonio | 122 | Wrong city |
| Alamo Heights city | San Antonio | 122 | Wrong city |
| Alpine city | San Antonio | 110 | **Wrong city (should be West TX!)** |
| Willow Park city | El Paso | 70 | Wrong city |
| Parker city | Dallas | 83 | Wrong city |
| San Diego city | **Rio Grande City** | 8 | **Wrong city (102 miles off!)** |

**See `geocoding_errors.csv` for complete list.**

---

## Root Cause

### The Problem

The system uses this fallback logic:
```python
if census_coordinates_unavailable:
    lat, lon = geocode_city(city_name, 'TX')  # ← PROBLEM!
```

**Geocoding services (Nominatim/HERE) fail because:**

1. **Ambiguous city names**
   - "Alamo city" → Returns "Alamo Heights" (San Antonio neighborhood)
   - "Alpine city" → Returns a location in San Antonio metro area
   - "Parker city" → Returns a Dallas suburb

2. **Multiple places with same name**
   - Texas has many cities with generic names
   - Geocoding returns the most "popular" match (usually wrong)

3. **Neighborhoods vs. Cities**
   - Many Census "places" are neighborhoods within larger cities
   - Geocoding treats them as part of the parent city

### Why Census Coordinates Weren't Used

The Census **Place API** (`/data/2020/dec/pl`) **doesn't include geographic coordinates** by default. The system had to geocode city names, which is unreliable.

---

## Data Integrity Impact

### What's Wrong in Current Data

1. **Gym counts are incorrect**
   - Cities with wrong coordinates count gyms from other cities
   - Actual cities are under-counted

2. **Investment analysis is invalid**
   - Market sizing wrong (counting San Antonio gyms as "Alamo city")
   - Competition analysis wrong

3. **Geographic analysis broken**
   - Coast distance correct (town center is right)
   - But gym locations are wrong relative to "city"

### What's Still Correct

✅ **Gym data itself is accurate** (coordinates, addresses, names)  
✅ **Coast distance filtering** (uses town coordinates correctly)  
✅ **Population data** (comes from Census, not geocoding)  
✅ **Gym-to-analyzing-city distance** (all within 20 miles of the search center)

The problem is **which city the search center was attributed to**.

---

## Solution

### Correct Approach

Use **Census Tiger/Line Internal Point files** which contain official coordinates for all Census places:

```
Option 1: Census Tiger/Line Internal Point Shapefile
URL: https://www2.census.gov/geo/tiger/TIGER2020/PLACEPOINT/
File: tl_2020_48_placepoint.shp (Texas places)
Contains: Official internal point (centroid) for each Census place

Option 2: Census Gazetteer Files  
URL: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/
File: 2020_Gaz_place_national.txt
Contains: Name, FIPS, Lat, Lon for all US places
```

### Implementation Steps

1. **Download official Census coordinates**
   ```python
   # Use Census Gazetteer file (simple text format)
   gazetteer_url = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gaz_place_national.txt"
   # Filter to Texas (USPS = TX)
   # Match by FIPS code (not name!)
   ```

2. **Match by FIPS code, not name**
   ```python
   # Current (WRONG):
   coords = geocode_city(place_name)  # Ambiguous!
   
   # Correct:
   coords = get_census_coords_by_fips(place_fips)  # Exact match!
   ```

3. **Validate coordinates**
   ```python
   # After getting coordinates, verify:
   # - Latitude in Texas range (25.5 to 36.5)
   # - Longitude in Texas range (-106.5 to -93.5)
   # - Distance from expected location < 50 miles
   ```

4. **Re-run analysis**
   - Clear all cache files
   - Use corrected coordinates
   - Regenerate all gym assignments

---

## Immediate Actions Required

### Priority 1: Fix Coordinate Source ⚠️

**DO NOT USE:**
- ❌ Nominatim geocoding
- ❌ HERE geocoding API
- ❌ Google geocoding
- ❌ Any name-based geocoding

**USE INSTEAD:**
- ✅ Census Gazetteer file (official coordinates by FIPS)
- ✅ Census Tiger/Line shapefiles
- ✅ Match by FIPS code, not name

### Priority 2: Validate Current Data 🔍

Before re-running, identify which cities in current data are trustworthy:
- Cities where `actual_city` matches `analyzed_from_city` → Probably OK
- Cities in geocoding_errors.csv → **INVALID, discard**

### Priority 3: Re-run Analysis 🔄

1. Update `gym_analysis.py` to use Census Gazetteer
2. Clear cache: `rm -rf raw/cache/geocoding/*`
3. Re-run: `python gym_analysis.py`
4. Validate: Check that San Diego finds San Diego gyms, not Rio Grande

---

## Files Generated

1. ✅ `geocoding_errors.csv` - Complete list of 127 affected cities
2. ✅ `check_san_diego_finding_rio.py` - Proof of concept test
3. ✅ `find_all_geocoding_errors.py` - Detection script
4. ✅ `CRITICAL_GEOCODING_ISSUE_SUMMARY.md` - This document

---

## Estimated Impact on Business Decisions

### High-Risk Decisions

If investment decisions were made based on current data for these cities, they are **invalid**:
- Alamo city, Terrell Hills, Alamo Heights (all showing San Antonio data)
- Alpine city (showing San Antonio, should be West Texas)
- San Diego city (showing Rio Grande City data)
- Willow Park, Argyle (showing El Paso data)
- Parker, Cockrell Hill, University Park (showing Dallas data)

**→ Any analysis on these 127 cities should be discarded.**

### Safe Cities

Cities NOT in `geocoding_errors.csv` are likely accurate:
- Large cities: Houston, Dallas, Austin, San Antonio, Fort Worth (correctly geocoded)
- Cities where >80% of gyms match the city name
- ~258 cities (67%) appear unaffected

---

## Next Steps

**Option A: Quick Fix (30 minutes)**
- Download Census Gazetteer
- Update coordinate lookup in code
- Re-run for affected cities only

**Option B: Complete Re-run (2-3 hours)**
- Fix geocoding system
- Clear all caches
- Re-run entire analysis from scratch
- Validate all coordinates

**Option C: Manual Fix (Not Recommended)**
- Manually correct 127 city coordinates
- Risk of human error
- Time-consuming

**Recommendation:** **Option B** - Complete re-run with proper coordinates

---

## Lessons Learned

1. **Never trust geocoding for authoritative data**
   - Geocoding APIs optimize for user queries, not data accuracy
   - Always use official government coordinates when available

2. **Validate inputs, not just outputs**
   - We validated that gyms were within 20 miles (correct)
   - But didn't validate that 20-mile center was at the right city (wrong)

3. **FIPS codes are authoritative, names are not**
   - Multiple places can have same name
   - FIPS code uniquely identifies every Census place

4. **Always spot-check edge cases**
   - User's observation about San Diego/Rio Grande caught this
   - Automated validation would have caught it earlier

---

*Document generated: 2025-10-30*  
*Severity: CRITICAL*  
*Action Required: YES - Re-run analysis with correct coordinates*

