#!/usr/bin/env python3
"""
Download a free city-to-ZIP code database for accurate geocoding.
Uses SimpleMaps free US Cities database.
"""

import requests
import pandas as pd
import json

print("="*80)
print("DOWNLOADING CITY-ZIP DATABASE")
print("="*80)

# SimpleMaps offers a free basic US cities database
# Alternative: Use the uszipcode Python library

print("\nOption 1: Installing uszipcode library...")

import subprocess
import sys

try:
    # Check if uszipcode is installed
    import uszipcode
    print("  + uszipcode already installed")
except ImportError:
    print("  Installing uszipcode...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "uszipcode", "-q"])
    print("  + Installed successfully")

# Now use uszipcode to get city ZIP codes
from uszipcode import SearchEngine

search = SearchEngine()

print("\n" + "="*80)
print("TESTING USZIPCODE LIBRARY")
print("="*80)

# Test cases
test_cities = [
    ('Alpine', 'TX', 'Brewster'),  # West Texas
    ('Killeen', 'TX', 'Bell'),
    ('San Diego', 'TX', 'Duval'),
]

print("\nTesting city lookups:\n")

texas_cities_with_zips = []

for city, state, county in test_cities:
    print(f"{city}, {state} ({county} County):")
    
    # Search by city and state
    results = search.by_city_and_state(city, state)
    
    if results:
        # Filter to correct county if multiple matches
        county_matches = [r for r in results if r.county and county.lower() in r.county.lower()]
        
        if county_matches:
            match = county_matches[0]
        else:
            match = results[0]
        
        print(f"  ZIP: {match.zipcode}")
        print(f"  Lat/Lon: {match.lat:.4f}, {match.lng:.4f}")
        print(f"  County: {match.county}")
        print(f"  + Found!")
    else:
        print(f"  X Not found")
    print()

# Now get all Texas cities
print("\n" + "="*80)
print("EXTRACTING ALL TEXAS CITIES WITH ZIP CODES")
print("="*80)

print("\nSearching database for all Texas cities...")

# Get all ZIP codes in Texas
texas_zips = search.by_state('TX')

print(f"Found {len(texas_zips)} ZIP codes in Texas")

# Create city lookup
city_zip_lookup = {}

for zipcode_obj in texas_zips:
    if zipcode_obj.major_city:
        city_name = zipcode_obj.major_city
        
        if city_name not in city_zip_lookup:
            city_zip_lookup[city_name] = {
                'zip': zipcode_obj.zipcode,
                'lat': zipcode_obj.lat,
                'lon': zipcode_obj.lng,
                'county': zipcode_obj.county
            }

print(f"\nExtracted {len(city_zip_lookup)} unique cities")

# Save to JSON
with open('texas_city_zip_lookup.json', 'w') as f:
    json.dump(city_zip_lookup, f, indent=2)

print(f"Saved to: texas_city_zip_lookup.json")

# Test lookup
print("\n" + "="*80)
print("TESTING LOOKUP FILE")
print("="*80)

for test_city in ['Alpine', 'Killeen', 'San Diego', 'Lubbock', 'Houston']:
    if test_city in city_zip_lookup:
        info = city_zip_lookup[test_city]
        print(f"\n{test_city}:")
        print(f"  ZIP: {info['zip']}")
        print(f"  Coords: {info['lat']:.4f}, {info['lon']:.4f}")
        print(f"  County: {info['county']}")
    else:
        print(f"\n{test_city}: Not found in lookup")

print("\n" + "="*80)
print("SUCCESS!")
print("="*80)
print("""
We now have a local ZIP code database for all Texas cities!

NEXT STEP:
Update gym_analysis.py to use this lookup file when geocoding.
This will give us accurate coordinates for all cities.
""")

