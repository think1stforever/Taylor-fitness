#!/usr/bin/env python3
"""Debug why Little Elm has wrong coordinates."""

import pandas as pd
import requests

print("="*80)
print("DEBUGGING LITTLE ELM COORDINATES")
print("="*80)

# Check our data
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
little_elm = df[df['town_name'] == 'Little Elm city'].iloc[0]

print(f"\nOur data:")
print(f"  City: {little_elm['town_name']}")
print(f"  Census FIPS (stored): {little_elm['census_fips']}")
print(f"  Coordinates: {little_elm['lat']:.4f}, {little_elm['lon']:.4f}")

# Check what we looked up in Gazetteer
print(f"\nWhat we constructed for lookup:")
fips_stored = str(little_elm['census_fips']).zfill(5)
full_fips_constructed = f"48{fips_stored}"
print(f"  Stored FIPS: {little_elm['census_fips']}")
print(f"  Zero-padded: {fips_stored}")
print(f"  With state prefix (48): {full_fips_constructed}")

# Download Gazetteer and find Little Elm
print(f"\nChecking Census Gazetteer...")
r = requests.get('https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/2023_gaz_place_48.txt')
lines = r.text.strip().split('\n')

print(f"\nSearching for 'Little Elm' in Gazetteer:")
for line in lines[1:]:  # Skip header
    parts = line.split('\t')
    if len(parts) > 11 and 'Little Elm' in parts[3]:
        print(f"\n  FOUND: {parts[3]}")
        print(f"    FIPS: {parts[1]}")
        print(f"    Lat: {parts[10]}")
        print(f"    Lon: {parts[11]}")
        
        if parts[1] == full_fips_constructed:
            print(f"    ++ MATCHES our lookup!")
        else:
            print(f"    XX DOES NOT MATCH our lookup ({full_fips_constructed})")

print(f"\nSearching for FIPS '{full_fips_constructed}' in Gazetteer:")
for line in lines[1:]:
    parts = line.split('\t')
    if len(parts) > 11 and parts[1] == full_fips_constructed:
        print(f"\n  FIPS {full_fips_constructed} found:")
        print(f"    Name: {parts[3]}")
        print(f"    Lat: {parts[10]}")
        print(f"    Lon: {parts[11]}")
        break
else:
    print(f"\n  XX FIPS {full_fips_constructed} NOT FOUND in Gazetteer!")

print("\n" + "="*80)
print("DIAGNOSIS")
print("="*80)
print("""
If the FIPS code we constructed doesn't exist in Gazetteer, then:
1. The census_fips in our data is WRONG
2. OR we're constructing the lookup key incorrectly
3. OR the Census API gave us bad FIPS codes initially

The correct Little Elm FIPS should be 4843012.
Check if our stored FIPS matches this.
""")

