#!/usr/bin/env python3
"""Check Selma coordinates and population."""

import pandas as pd

# Load data
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
selma = df[df['town_name'].str.contains('Selma', case=False, na=False)]

print("Selma in current file:")
for _, city in selma.iterrows():
    print(f"  {city['town_name']}")
    print(f"    Population: {int(city['population']):,}")
    print(f"    Coordinates: {city['lat']:.4f}, {city['lon']:.4f}")
    print(f"    Census FIPS: {city['census_fips']}")
    print(f"    Population 2010: {city.get('population_2010', 'N/A')}")
    print(f"    Population 2020: {city.get('population_2020', 'N/A')}")

# Check what was in coordinate fixes log
print("\nChecking coordinate fixes log...")
df_fixes = pd.read_csv('coordinate_fixes_log.csv')
selma_fix = df_fixes[df_fixes['city'].str.contains('Selma', case=False, na=False)]

if len(selma_fix) > 0:
    print("\nSelma coordinate change:")
    for _, fix in selma_fix.iterrows():
        print(f"  City: {fix['city']}")
        print(f"  Old coords: {fix['old_lat']:.4f}, {fix['old_lon']:.4f}")
        print(f"  New coords: {fix['new_lat']:.4f}, {fix['new_lon']:.4f}")
        print(f"  Title from API: {fix['title']}")
        print(f"  Query used: {fix['query']}")

