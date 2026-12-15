# Gym Analysis Fixes - Summary

## Issues Fixed

### 1. Opening Hours Formatting ✅
**Problem:** Opening hours showed raw JSON instead of readable text
```
Before: {'text': ['Mon-Fri: 9-5'], 'isOpen': true, ...}
After:  Mon-Fri: 9-5; Sat: 10-2
```

**Solution:**
- Updated `gym_analysis.py` to parse opening_hours during export
- Created `clean_opening_hours.py` to fix existing data
- Files: `texas_gym_analysis_cleaned.xlsx` (already created)

---

### 2. Incorrect City Assignment ✅
**Problem:** Gyms assigned to wrong city based on which city's analysis found them

**Example:**
- LA Fitness at "5500 Greenville Ave, **Dallas**, TX"
- Was labeled as "Garland city" because Garland's 20-mile radius captured it
- Should be labeled as "Dallas" (actual location)

**Solution:**
- Added `extract_city_from_address()` function to parse actual city from address
- Updated Gym dataclass with two fields:
  - `actual_city` - Where the gym is actually located (from address)
  - `analyzed_from_city` - Which city's 20-mile analysis found it

**Benefits:**
- Accurate gym counts per actual city
- Can still see which city's analysis captured each gym
- Better data for investment decisions

---

### 3. Geocoding for Missing Cities ⏳
**Status:** Running now

**Details:**
- 62 cities failed geocoding (not 133)
- The other 71 were excluded for being <60 min from coast (by design)
- Deleted failed geocoding cache to retry
- Script is currently re-running to capture more cities

---

## Excel File Changes

### New Column Structure (gyms sheet):

| Column | Description | Example |
|--------|-------------|---------|
| `actual_city` | Where gym is actually located | "Dallas" |
| `analyzed_from_city` | Which city's analysis found it | "Garland city" |
| `gym_name` | Business name | "LA Fitness" |
| `address` | Full address | "5500 Greenville Ave, Dallas, TX..." |
| `opening_hours` | Clean format | "Mon-Fri: 05:00-22:00; Sat: 08:00-20:00" |
| `categories` | Business categories | "Gym, Fitness Center" |
| `chain` | Franchise name | "LA Fitness" |
| ... | Other fields | ... |

---

## Expected Results After Re-run

### Cities:
- **Before:** 316 cities analyzed
- **After:** 330-350 cities (picking up 14-34 of the 62 failed geocoding)
- **Excluded:** ~105 cities too close to coast (intentional)

### Gyms:
- **Same count:** ~17,593 gyms
- **Better accuracy:** Each gym now shows correct actual_city
- **More context:** Can see which city's analysis captured each gym

---

## Files Generated

1. **`texas_gym_analysis_cleaned.xlsx`** ✅ Already created
   - Opening hours cleaned
   - Old city assignments (before fix)

2. **`texas_gym_analysis.xlsx`** ⏳ Being regenerated
   - Opening hours clean (built-in)
   - Correct city assignments
   - More cities (geocoding retry)

---

## How to Use the New Data

### Find gyms in a specific city:
```excel
Filter "actual_city" = "Dallas"
```

### Find which cities' analyses captured a gym:
```excel
Look at "analyzed_from_city" column
```

### See gym density in a city:
```excel
Pivot Table: actual_city (rows) → Count of gym_name (values)
```

### Compare cities with similar gym counts:
```excel
towns_summary sheet → Sort by gyms_within_10mi
```

---

## Status

**Current:** Script running in background
- Retrying geocoding for 62 cities
- Generating new Excel with fixed city assignments
- ETA: ~2-4 hours (depending on cities found)

**When complete:**
- `texas_gym_analysis.xlsx` will have all fixes
- Can delete `texas_gym_analysis_cleaned.xlsx` (superseded)


