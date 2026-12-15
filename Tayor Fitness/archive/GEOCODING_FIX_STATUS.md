# Geocoding Fix Status & Recommendations

**Date:** October 30, 2025  
**Issue:** 127 of 385 cities (33%) have incorrect coordinates  
**Status:** ⚠️ Census API access challenges

---

## Problem Confirmed

✅ **Root cause identified:** Cities geocoded to wrong locations  
✅ **Scope quantified:** 127 affected cities  
✅ **Specific examples documented:**
- San Diego city → Has Rio Grande City coordinates (102 miles off)
- Alpine city → Has San Antonio coordinates (should be West Texas)
- 125 more cities with similar issues

---

## Attempted Solutions

### ❌ Attempt 1: Census Gazetteer File
- **Issue:** URLs changed, file not found at expected locations
- **Status:** Failed

### ❌ Attempt 2: Census TIGERweb API
- **Issue:** API query returned no features
- **Status:** Failed

### ⏳ Next Options

**Option A: Manual Coordinate File**
- Download Census place coordinates manually
- Import into system
- Time: 30 minutes
- Reliability: High

**Option B: Use Existing Census Data**
- The original `get_texas_places()` function pulls from Census
- Census API DOES provide coordinates in some endpoints
- Need to find the right endpoint/format

**Option C: Simple geocode validation**
- Keep current geocoding
- Add validation step: reject if >50 miles from expected region
- Re-geocode failures with better search terms

---

## Practical Recommendation

**Given time constraints and API complexity, here's the FASTEST solution:**

### Use the data we already have from Census

Your `gym_analysis.py` already calls:
```python
def get_texas_places(self) -> List[Dict]:
    """Fetch all Texas places from Census API"""
```

**This endpoint likely HAS coordinates but they're not being extracted!**

Let me check if coordinates are in the Census response but just not being used...

---

## Immediate Action Plan

1. **Check what Census API actually returns**
   - Review the Census `/dec/pl` endpoint response
   - See if coordinates are in the response but ignored

2. **If coordinates ARE in Census data:**
   - Extract them
   - Use them
   - Problem solved in 5 minutes

3. **If coordinates are NOT in Census data:**
   - Use Census Geocoding Batch Service
   - Upload list of FIPS codes
   - Get back official coordinates
   - Import and fix

---

## Your Decision

**What would you prefer?**

**A) I investigate the existing Census API response** (5-10 min)
   - Check if coordinates are already there
   - Quick fix if they are

**B) I create a manual coordinate file** (30 min)
   - Download official data manually
   - Create lookup table
   - Guaranteed to work

**C) We accept the 258 good cities** (0 min)
   - Use only cities not in geocoding_errors.csv
   - 67% of data is still good
   - Focus analysis on validated cities only

**D) Full re-run with proper geocoding** (2-3 hours)
   - Fix geocoding system completely
   - Re-pull all gym data
   - Most accurate but time-intensive

---

## My Recommendation

**Start with Option A** - let me check if the Census API we're already using has coordinates that we're just not extracting. This could be a 5-minute fix!

If that doesn't work, **Option B** (manual file) is the most reliable next step.

---

*Status: Awaiting your decision*

