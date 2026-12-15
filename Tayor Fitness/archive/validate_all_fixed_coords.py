#!/usr/bin/env python3
"""Validate all fixed coordinates against Census population data."""

import pandas as pd
import json
import requests
import time

print("="*80)
print("VALIDATING ALL FIXED COORDINATES")
print("="*80)

# Load coordinate fixes
df_fixes = pd.read_csv('coordinate_fixes_log.csv')
print(f"\nTotal cities to validate: {len(df_fixes)}")

# Load Census cache for population reference
with open('raw/census_places_all_tx.json', 'r') as f:
    census_data = json.load(f)

census_map = {c['name']: c for c in census_data}

# Load config for HERE API
with open('config.json', 'r') as f:
    config = json.load(f)
    here_key = config.get('HERE_API_KEY', '')

def reverse_geocode_here(lat, lon):
    """Get the actual place name at these coordinates."""
    try:
        url = "https://revgeocode.search.hereapi.com/v1/revgeocode"
        params = {
            'at': f'{lat},{lon}',
            'apiKey': here_key,
            'limit': 1
        }
        
        response = requests.get(url, params=params, timeout=10)
        time.sleep(0.2)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            if items:
                address = items[0].get('address', {})
                city = address.get('city', '')
                county = address.get('county', '')
                return city, county
    except:
        pass
    return None, None

print("\n" + "="*80)
print("VALIDATING EACH FIXED COORDINATE")
print("="*80)

problems = []
validated = []

for idx, row in df_fixes.iterrows():
    city_name = row['city']
    new_lat = row['new_lat']
    new_lon = row['new_lon']
    title = row['title']
    
    # Get Census data for comparison
    census_info = census_map.get(city_name, {})
    census_pop = census_info.get('population', 0)
    census_fips = census_info.get('fips', 'N/A')
    
    print(f"\n{city_name}")
    print(f"  New coords: {new_lat:.4f}, {new_lon:.4f}")
    print(f"  HERE title: {title}")
    print(f"  Census pop: {census_pop:,}")
    
    # Reverse geocode to verify
    actual_city, actual_county = reverse_geocode_here(new_lat, new_lon)
    
    if actual_city:
        print(f"  Reverse geocode: {actual_city}, {actual_county} County")
        
        # Check if the city name matches (case-insensitive, ignore "city"/"town"/"CDP")
        city_base = city_name.replace(' city', '').replace(' town', '').replace(' CDP', '').strip().lower()
        actual_base = actual_city.lower()
        
        if city_base not in actual_base and actual_base not in city_base:
            print(f"  ** WARNING: City name mismatch!")
            print(f"     Expected: {city_name}")
            print(f"     At coords: {actual_city}")
            problems.append({
                'city': city_name,
                'expected': city_name,
                'actual_at_coords': f"{actual_city}, {actual_county} County",
                'lat': new_lat,
                'lon': new_lon,
                'census_pop': census_pop,
                'here_title': title
            })
        else:
            validated.append(city_name)
    else:
        print(f"  ** Could not reverse geocode")

print("\n" + "="*80)
print("VALIDATION SUMMARY")
print("="*80)

print(f"\nTotal validated: {len(validated)}")
print(f"Total problems: {len(problems)}")

if problems:
    print("\n" + "="*80)
    print("CITIES WITH INCORRECT COORDINATES")
    print("="*80)
    
    for p in problems:
        print(f"\n{p['city']}")
        print(f"  Census population: {p['census_pop']:,}")
        print(f"  Coordinates point to: {p['actual_at_coords']}")
        print(f"  HERE API title: {p['here_title']}")
        print(f"  Coords: {p['lat']:.4f}, {p['lon']:.4f}")
    
    # Save problems to CSV
    problems_df = pd.DataFrame(problems)
    problems_df.to_csv('coordinate_validation_problems.csv', index=False)
    print(f"\n+ Saved problems to: coordinate_validation_problems.csv")

print("\n" + "="*80)

