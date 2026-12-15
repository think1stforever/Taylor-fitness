#!/usr/bin/env python3
"""Get ZIP codes for Census places to use in geocoding."""

import requests
import json

print("="*80)
print("TESTING CENSUS API FOR ZIP CODE DATA")
print("="*80)

# Test: Can we get ZIP code for a specific place?
# Try with Killeen city (FIPS 48-39148)

print("\nTest 1: ACS endpoint with ZIP code data")
url = "https://api.census.gov/data/2020/acs/acs5"
params = {
    'get': 'NAME,B01003_001E',  # Name and total population
    'for': 'zip code tabulation area:76540'  # Killeen ZIP
}

try:
    response = requests.get(url, params=params, timeout=10)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Data: {data}")
except Exception as e:
    print(f"  Error: {e}")

# Check if there's a place-to-ZCTA relationship file
print("\nTest 2: Checking for place-ZCTA relationship data...")
print("(This would map Census places to ZIP codes)")

# The Census provides this but not via simple API
# It's typically in geographic relationship files

print("\n" + "="*80)
print("ALTERNATIVE: WEB SCRAPE OR MANUAL FILE")
print("="*80)
print("""
Census doesn't provide a simple API for place->ZIP mapping.

OPTIONS:
1. Use a third-party ZIP code database
   - HUD USPS ZIP Code Crosswalk Files
   - Free, downloadable
   
2. Use city's primary ZIP code from another source
   - SimpleMaps.com has free basic data
   - USCities database
   
3. Web scrape from city official websites
   
4. Use geocoding result's ZIP (reverse lookup)
   - Geocode without ZIP
   - Extract ZIP from result
   - Re-geocode with that ZIP to refine

Let me try option 4 (use HERE API reverse lookup)...
""")

# Test reverse geocoding
print("\nTest 3: Reverse geocoding to get ZIP code")

# Use known coordinates for Killeen
lat, lon = 31.12, -97.73

with open('config.json', 'r') as f:
    config = json.load(f)
here_api_key = config.get('HERE_API_KEY', '')

url = "https://revgeocode.search.hereapi.com/v1/revgeocode"
params = {
    'at': f'{lat},{lon}',
    'apiKey': here_api_key
}

try:
    response = requests.get(url, params=params, timeout=10)
    if response.status_code == 200:
        data = response.json()
        items = data.get('items', [])
        if items:
            address = items[0].get('address', {})
            zipcode = address.get('postalCode', '')
            city = address.get('city', '')
            
            print(f"  + SUCCESS!")
            print(f"  Coords: {lat}, {lon}")
            print(f"  City: {city}")
            print(f"  ZIP: {zipcode}")
            
            print("\n" + "="*80)
            print("SOLUTION FOUND!")
            print("="*80)
            print("""
We can use a TWO-STEP geocoding process:

STEP 1: Initial geocode (may be ambiguous)
  Query: "Alpine, Texas"
  Result: May get wrong Alpine

STEP 2: Reverse geocode to get ZIP
  Input: Coordinates from step 1
  Result: ZIP code for that location

STEP 3: Re-geocode with ZIP
  Query: "Alpine, {ZIP}, TX"
  Result: Correct Alpine for that ZIP

This self-corrects for the right location!

OR SIMPLER: Just download a free ZIP code database.
""")
except Exception as e:
    print(f"  Error: {e}")

