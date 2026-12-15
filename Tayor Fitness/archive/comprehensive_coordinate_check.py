#!/usr/bin/env python3
"""Check coordinates for multiple cities that ARE in the dataset."""

import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

print("="*80)
print("COMPREHENSIVE CITY HALL COORDINATE VERIFICATION")
print("="*80)

print(f"\nTotal cities in dataset: {len(df)}")
print("\nShowing first 10 cities with their coordinates:\n")

# Show first 10 cities
for idx, town in df.head(10).iterrows():
    print(f"{idx+1}. {town['town_name']}")
    print(f"   Coords: {town['lat']:.4f}, {town['lon']:.4f}")
    print(f"   Pop: {town.get('population', 'N/A'):,}")
    print(f"   Gyms: {town.get('num_all_gyms', 0)}")

# Now test known cities with expected coordinates
print("\n" + "="*80)
print("TESTING KNOWN CITIES")
print("="*80)

known_cities = [
    ('Garland city', 32.91, -96.64, 'Dallas suburb'),
    ('Frisco city', 33.15, -96.82, 'North Dallas'),
    ('Amarillo city', 35.20, -101.83, 'Texas Panhandle'),
    ('Georgetown city', 30.63, -97.68, 'North of Austin'),
    ('Leander city', 30.58, -97.85, 'Northwest of Austin'),
]

results = []

for city_name, expected_lat, expected_lon, description in known_cities:
    city_rows = df[df['town_name'] == city_name]
    
    if len(city_rows) > 0:
        city = city_rows.iloc[0]
        actual_lat = city['lat']
        actual_lon = city['lon']
        
        distance = haversine_distance(actual_lat, actual_lon, expected_lat, expected_lon)
        
        is_correct = distance <= 10
        symbol = "+" if is_correct else "X"
        
        print(f"\n{symbol} {city_name} ({description})")
        print(f"  Actual:   {actual_lat:.4f}, {actual_lon:.4f}")
        print(f"  Expected: {expected_lat:.4f}, {expected_lon:.4f}")
        print(f"  Error: {distance:.1f} miles")
        
        results.append(is_correct)
    else:
        print(f"\nX {city_name}: NOT FOUND")
        results.append(False)

print("\n" + "="*80)
print("VERIFICATION SUMMARY")
print("="*80)

correct_count = sum(results)
total_count = len(results)

print(f"\n  Correct: {correct_count}/{total_count}")
print(f"  Wrong: {total_count - correct_count}/{total_count}")

if correct_count == total_count:
    print("\n  + ALL MAJOR CITIES HAVE CORRECT COORDINATES!")
elif correct_count >= total_count * 0.8:
    print("\n  ~ MOST cities are correct, some issues remain")
else:
    print("\n  X SIGNIFICANT COORDINATE ERRORS DETECTED")

print("\n" + "="*80)

