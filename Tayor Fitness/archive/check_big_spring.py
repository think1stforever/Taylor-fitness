#!/usr/bin/env python3
"""Check Big Spring coordinates and location."""

import pandas as pd

df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
big_spring = df[df['town_name'] == 'Big Spring city'].iloc[0]

print("Big Spring city:")
print(f"  Coordinates: {big_spring['lat']:.4f}, {big_spring['lon']:.4f}")
print(f"  Population: {int(big_spring['population']):,}")
print(f"  Census FIPS: {big_spring['census_fips']}")
print(f"  Coast distance: {big_spring['straight_line_miles_to_coast']:.1f} miles")

# Big Spring is in West Texas (Howard County)
# Expected coordinates: around 32.25, -101.47
expected_lat = 32.25
expected_lon = -101.47

lat_diff = abs(big_spring['lat'] - expected_lat)
lon_diff = abs(big_spring['lon'] - expected_lon)

print(f"\nExpected (West Texas): ~{expected_lat}, ~{expected_lon}")
print(f"  Latitude difference: {lat_diff:.4f} degrees (~{lat_diff * 69:.1f} miles)")
print(f"  Longitude difference: {lon_diff:.4f} degrees (~{lon_diff * 50:.1f} miles)")

if lat_diff < 0.1 and lon_diff < 0.1:
    print("\n++ CORRECT - Big Spring is in West Texas")
else:
    print("\nXX WRONG - Big Spring coordinates are off")

# Check if it was in the issues
import os
if os.path.exists('ISSUES_gyms.csv'):
    issues = pd.read_csv('ISSUES_gyms.csv')
    big_spring_issues = issues[issues['city'] == 'Big Spring city']
    if len(big_spring_issues) > 0:
        print(f"\nBig Spring HAD {len(big_spring_issues)} gym issues")
    else:
        print("\nBig Spring had NO gym issues")

