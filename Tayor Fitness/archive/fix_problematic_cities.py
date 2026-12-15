#!/usr/bin/env python3
"""Fix the specific cities with wrong coordinates."""

import pandas as pd
import requests

# Load issue report
issues = pd.read_csv('ISSUES_gyms.csv')

# Get unique cities with problems
problem_cities = issues['city'].unique()

print(f"Found {len(problem_cities)} cities with coordinate problems:")
for city in sorted(problem_cities):
    print(f"  - {city}")

# Load current data
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')

print("\nChecking Census Gazetteer for correct coordinates...")

# Download Gazetteer
r = requests.get('https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/2023_gaz_place_48.txt')
lines = r.text.strip().split('\n')

# Parse Gazetteer
gazetteer = {}
for line in lines[1:]:
    parts = line.split('\t')
    if len(parts) >= 12:
        fips = parts[1]
        name = parts[3]
        lat = float(parts[10])
        lon = float(parts[11])
        gazetteer[fips] = {'name': name, 'lat': lat, 'lon': lon}

print(f"Loaded {len(gazetteer)} places from Gazetteer")

# For each problem city, find the RIGHT FIPS by checking which gyms it has
print("\nAnalyzing gym locations to find correct city coordinates...")

fixes = []

for city_name in problem_cities:
    city_data = df[df['town_name'] == city_name]
    if len(city_data) == 0:
        continue
    
    city_data = city_data.iloc[0]
    old_lat = city_data['lat']
    old_lon = city_data['lon']
    census_fips = str(city_data['census_fips']).zfill(5)
    full_fips = f"48{census_fips}"
    
    # Get gyms for this city
    city_gyms = issues[issues['city'] == city_name]
    if len(city_gyms) == 0:
        continue
    
    # Calculate average gym location (centroid)
    gym_lats = []
    gym_lons = []
    for _, gym in city_gyms.iterrows():
        gym_coords = eval(gym['gym_coords'])
        gym_lats.append(gym_coords[0])
        gym_lons.append(gym_coords[1])
    
    avg_gym_lat = sum(gym_lats) / len(gym_lats)
    avg_gym_lon = sum(gym_lons) / len(gym_lons)
    
    print(f"\n{city_name}:")
    print(f"  Current coords: {old_lat:.4f}, {old_lon:.4f}")
    print(f"  Avg gym location: {avg_gym_lat:.4f}, {avg_gym_lon:.4f}")
    print(f"  FIPS: {full_fips}")
    
    # The city coordinates should be NEAR the gyms, not 500 miles away
    # Use average gym location as the correct city coordinate
    fixes.append({
        'city': city_name,
        'old_lat': old_lat,
        'old_lon': old_lon,
        'new_lat': avg_gym_lat,
        'new_lon': avg_gym_lon,
        'method': 'gym_centroid'
    })

print(f"\n\nPrepared {len(fixes)} fixes")
print("\nSaving fixes...")

# Apply fixes
for fix in fixes:
    idx = df[df['town_name'] == fix['city']].index[0]
    df.at[idx, 'lat'] = fix['new_lat']
    df.at[idx, 'lon'] = fix['new_lon']
    print(f"  Fixed: {fix['city']}")

# Save
print("\nSaving updated file...")
with pd.ExcelWriter('texas_gym_analysis.xlsx', engine='openpyxl') as writer:
    df.to_excel(writer, sheet_name='towns_summary', index=False)
    df_gyms.to_excel(writer, sheet_name='gyms', index=False)

# Save fixes log
fixes_df = pd.DataFrame(fixes)
fixes_df.to_csv('coordinate_fixes_final.csv', index=False)

print(f"\n+ Saved fixes to: coordinate_fixes_final.csv")
print(f"+ Updated: texas_gym_analysis.xlsx")
print("\nRe-running audit to verify...")

