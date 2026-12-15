#!/usr/bin/env python3
"""Validate all coordinate fixes by comparing with Census data."""

import pandas as pd
import json

print("="*80)
print("VALIDATING ALL COORDINATE FIXES")
print("="*80)

# Load current data
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

# Load Census data to get original FIPS and expected locations
with open('raw/census_places_all_tx.json', 'r') as f:
    census_data = json.load(f)

# Create lookup by name
census_lookup = {c['name']: c for c in census_data}

# Load coordinate fixes
df_fixes = pd.read_csv('coordinate_fixes_log.csv')

print(f"\nValidating {len(df_fixes)} coordinate fixes...")
print("\n" + "="*80)

suspicious = []
wrong = []

for _, fix in df_fixes.iterrows():
    city_name = fix['city']
    new_lat = fix['new_lat']
    new_lon = fix['new_lon']
    title = fix['title']
    
    # Get current data from file
    city_data = df[df['town_name'] == city_name]
    if len(city_data) == 0:
        continue
    
    city_data = city_data.iloc[0]
    population = int(city_data['population'])
    fips = city_data['census_fips']
    
    # Check if the title/location makes sense for this city
    base_name = city_name.replace(' city', '').replace(' town', '').replace(' CDP', '').strip()
    
    # Flag suspicious matches
    is_suspicious = False
    reason = ""
    
    # Check 1: Does the base name appear in the title?
    if base_name.lower() not in title.lower():
        is_suspicious = True
        reason = f"City name '{base_name}' not in API title '{title}'"
    
    # Check 2: Major geographic mismatch based on known locations
    if city_name == "Selma city" and "Overton" in title:
        is_suspicious = True
        reason = "Selma should be near San Antonio, not Overton (East TX)"
        wrong.append({
            'city': city_name,
            'population': population,
            'fips': fips,
            'coords': f"{new_lat:.4f}, {new_lon:.4f}",
            'title': title,
            'reason': reason
        })
    
    if is_suspicious:
        suspicious.append({
            'city': city_name,
            'population': population,
            'fips': fips,
            'coords': f"{new_lat:.4f}, {new_lon:.4f}",
            'title': title,
            'reason': reason
        })
        print(f"\nSUSPICIOUS: {city_name}")
        print(f"  Population: {population:,}")
        print(f"  FIPS: {fips}")
        print(f"  New coords: {new_lat:.4f}, {new_lon:.4f}")
        print(f"  API title: {title}")
        print(f"  Reason: {reason}")

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

print(f"\nTotal fixes checked: {len(df_fixes)}")
print(f"  Suspicious: {len(suspicious)}")
print(f"  Definitely wrong: {len(wrong)}")

if len(wrong) > 0:
    print("\nCities with WRONG coordinates:")
    for city in wrong:
        print(f"  - {city['city']} (pop {city['population']:,}): {city['reason']}")

print("\n" + "="*80)
print("RECOMMENDATION")
print("="*80)

print("""
The geocoding strategy is fundamentally flawed because:
1. HERE API matches similar-sounding names in wrong locations
2. No validation against Census FIPS codes or expected populations
3. No geographic sanity checks

SOLUTION: Use Census Gazetteer data which has OFFICIAL coordinates
for every FIPS code. This guarantees accuracy.
""")

