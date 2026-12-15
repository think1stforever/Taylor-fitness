#!/usr/bin/env python3
"""Check geocoding for specific problematic cities."""

import json
import os
import pandas as pd

print("="*80)
print("CHECKING SPECIFIC CITY GEOCODING")
print("="*80)

# Load base analysis to see what coordinates were used
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

# Check the problematic coordinate
problem_coord = (34.5307, -100.6809)
cities_with_problem = df[
    (df['lat'].round(4) == round(problem_coord[0], 4)) & 
    (df['lon'].round(4) == round(problem_coord[1], 4))
]

print(f"\nCities with coordinate {problem_coord[0]:.4f}, {problem_coord[1]:.4f}:")
print(f"  Total: {len(cities_with_problem)}")
for _, city in cities_with_problem.head(10).iterrows():
    print(f"    - {city['town_name']}")

# Check if these cities have geocoding cache
print("\nChecking geocoding cache for these cities...")
for _, city in cities_with_problem.head(5).iterrows():
    city_name = city['town_name']
    
    # Try different cache file patterns
    possible_files = [
        f"raw/geocode_{city_name}_TX.json",
        f"raw/geocode_{city_name} city_TX.json",
        f"raw/geocode_{city_name} CDP_TX.json",
        f"raw/geocode_{city_name} town_TX.json"
    ]
    
    found = False
    for cache_file in possible_files:
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                data = json.load(f)
            print(f"\n  {city_name}:")
            print(f"    Cache file: {cache_file}")
            print(f"    Cached coords: {data.get('lat'):.4f}, {data.get('lon'):.4f}")
            print(f"    Source: {data.get('source', 'unknown')}")
            print(f"    Query: {data.get('query', 'N/A')}")
            print(f"    Title: {data.get('title', 'N/A')}")
            found = True
            break
    
    if not found:
        print(f"\n  {city_name}: NO CACHE FILE FOUND")

# Check census places cache to see what they originally had
print("\n" + "="*80)
print("CHECKING CENSUS PLACES CACHE")
print("="*80)

census_file = 'raw/census_places_all_tx.json'
if os.path.exists(census_file):
    with open(census_file, 'r') as f:
        census_data = json.load(f)
    
    # Check what Census had for these cities
    for _, city in cities_with_problem.head(5).iterrows():
        city_name = city['town_name']
        
        # Find in census data
        census_city = next((c for c in census_data if c['name'] == city_name), None)
        
        if census_city:
            census_lat = census_city.get('city_hall_lat')
            census_lon = census_city.get('city_hall_lon')
            print(f"\n  {city_name}:")
            print(f"    Census coords: {census_lat}, {census_lon}")
            print(f"    Census FIPS: {census_city.get('fips', 'N/A')}")
            
            if census_lat is None or census_lon is None:
                print(f"    ** CENSUS HAD NO COORDINATES - THIS IS THE PROBLEM **")
        else:
            print(f"\n  {city_name}: NOT FOUND IN CENSUS CACHE")
else:
    print("  No census cache file found")

print("\n" + "="*80)
print("ROOT CAUSE IDENTIFICATION")
print("="*80)
print("""
If Census cache shows NULL coordinates, then these cities failed geocoding
and defaulted to a fallback coordinate (34.5307, -100.6809).

The geocode_city function should have tried multiple strategies but 
apparently returned None, which then got replaced with a default value.
""")

print("\n" + "="*80)

