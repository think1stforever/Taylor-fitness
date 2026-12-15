#!/usr/bin/env python3
"""Diagnose where duplicate coordinates are coming from."""

import pandas as pd
import json
import os

print("="*80)
print("DIAGNOSING DUPLICATE COORDINATES")
print("="*80)

# Check base analysis file (from API pulls)
print("\n1. Checking BASE analysis file (texas_gym_analysis.xlsx)...")
df_base = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df_base['coord_key'] = df_base['lat'].round(4).astype(str) + '_' + df_base['lon'].round(4).astype(str)
duplicates_base = df_base[df_base.duplicated(subset=['coord_key'], keep=False)].sort_values('coord_key')

if len(duplicates_base) > 0:
    print(f"  PROBLEM IN BASE FILE: {len(duplicates_base)} cities with duplicate coords")
    print(f"  {len(duplicates_base['coord_key'].unique())} unique duplicate pairs")
    
    # Show the problematic coordinate
    for coord in duplicates_base['coord_key'].unique()[:3]:
        cities = duplicates_base[duplicates_base['coord_key'] == coord]
        lat = cities.iloc[0]['lat']
        lon = cities.iloc[0]['lon']
        print(f"\n    Coords: {lat:.4f}, {lon:.4f}")
        for _, city in cities.head(5).iterrows():
            print(f"      - {city['town_name']}")
else:
    print("  + BASE FILE IS CLEAN - no duplicates")

# Check projections file
print("\n2. Checking PROJECTIONS file (texas_gym_analysis_with_projections.xlsx)...")
df_proj = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='towns_with_projections')
df_proj['coord_key'] = df_proj['lat'].round(4).astype(str) + '_' + df_proj['lon'].round(4).astype(str)
duplicates_proj = df_proj[df_proj.duplicated(subset=['coord_key'], keep=False)].sort_values('coord_key')

if len(duplicates_proj) > 0:
    print(f"  PROBLEM IN PROJECTIONS FILE: {len(duplicates_proj)} cities with duplicate coords")
    print(f"  {len(duplicates_proj['coord_key'].unique())} unique duplicate pairs")
else:
    print("  + PROJECTIONS FILE IS CLEAN - no duplicates")

# Check geocoding cache
print("\n3. Checking GEOCODING CACHE...")
geocoding_dir = 'geocoding'
if os.path.exists(geocoding_dir):
    cache_files = [f for f in os.listdir(geocoding_dir) if f.endswith('.json')]
    print(f"  Found {len(cache_files)} cached geocoding results")
    
    # Sample check on problematic cities
    problem_cities = ['Baytown', 'Buda', 'Willow Park', 'Barton Creek', 'Sonterra']
    
    for city in problem_cities:
        cache_file = f'geocode_{city} city_TX.json'
        cache_path = os.path.join(geocoding_dir, cache_file)
        if os.path.exists(cache_path):
            with open(cache_path, 'r') as f:
                data = json.load(f)
                print(f"  {city}: {data.get('lat'):.4f}, {data.get('lon'):.4f} (source: {data.get('source', 'unknown')})")
else:
    print("  No geocoding cache directory found")

# Check census places cache
print("\n4. Checking CENSUS PLACES CACHE...")
census_cache = 'census_places_all_tx.json'
if os.path.exists(census_cache):
    with open(census_cache, 'r') as f:
        census_data = json.load(f)
    
    print(f"  Found {len(census_data)} cities in census cache")
    
    # Check for duplicates in census data
    coords_map = {}
    for city in census_data:
        lat = city.get('city_hall_lat')
        lon = city.get('city_hall_lon')
        if lat and lon:
            key = f"{round(lat, 4)}_{round(lon, 4)}"
            if key not in coords_map:
                coords_map[key] = []
            coords_map[key].append(city['name'])
    
    dup_coords = {k: v for k, v in coords_map.items() if len(v) > 1}
    if dup_coords:
        print(f"  PROBLEM IN CENSUS CACHE: {len(dup_coords)} coordinate pairs with duplicates")
        for coord, cities in list(dup_coords.items())[:3]:
            print(f"    {coord}: {', '.join(cities[:5])}")
    else:
        print("  + CENSUS CACHE IS CLEAN")
else:
    print("  No census cache found")

print("\n" + "="*80)
print("DIAGNOSIS SUMMARY")
print("="*80)

if len(duplicates_base) > 0:
    print("\n! ROOT CAUSE: Base analysis file has duplicate coordinates")
    print("  This means the problem is in the geocoding step during gym_analysis.py")
    print("\n  SOLUTION: Re-run geocoding for affected cities")
else:
    print("\n! ROOT CAUSE: Duplicates introduced AFTER base analysis")
    print("  This means the problem is in the projections merge or data processing")
    print("\n  SOLUTION: Check how projections file was created")

print("\n" + "="*80)

