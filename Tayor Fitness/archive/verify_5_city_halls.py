#!/usr/bin/env python3
"""Verify 5 city hall coordinates are correct."""

import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in miles."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

# Load results
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

print("="*80)
print("VERIFYING CITY HALL COORDINATES")
print("="*80)

# Test cases: (city_name, expected_lat, expected_lon, tolerance_miles, description)
test_cases = [
    ('San Diego city', 27.76, -98.24, 5, 'Border town in South Texas'),
    ('Alpine city', 30.36, -103.66, 5, 'West Texas (Big Bend region)'),
    ('Killeen city', 31.12, -97.73, 5, 'Central Texas (near Fort Hood)'),
    ('Lubbock city', 33.58, -101.86, 5, 'Northwest Texas (plains region)'),
    ('Houston city', 29.76, -95.37, 5, 'Southeast Texas (major city)')
]

print(f"\nTotal cities in analysis: {len(df)}")
print("\nVerifying 5 key cities:\n")

results = []

for city_name, expected_lat, expected_lon, tolerance, description in test_cases:
    city_rows = df[df['town_name'].str.contains(city_name, case=False, na=False)]
    
    if len(city_rows) > 0:
        city = city_rows.iloc[0]
        actual_lat = city['lat']
        actual_lon = city['lon']
        
        # Calculate distance from expected
        distance = haversine_distance(actual_lat, actual_lon, expected_lat, expected_lon)
        
        is_correct = distance <= tolerance
        status = "CORRECT" if is_correct else "WRONG"
        symbol = "+" if is_correct else "X"
        
        print(f"{symbol} {city_name}")
        print(f"  Description: {description}")
        print(f"  Actual coords: {actual_lat:.4f}, {actual_lon:.4f}")
        print(f"  Expected coords: {expected_lat:.4f}, {expected_lon:.4f}")
        print(f"  Distance from expected: {distance:.1f} miles")
        print(f"  Status: {status}")
        
        if not is_correct:
            print(f"  ** ERROR: Coordinates are {distance:.1f} miles off! **")
        
        print()
        
        results.append({
            'city': city_name,
            'status': status,
            'distance_error': distance
        })
    else:
        print(f"X {city_name}")
        print(f"  NOT FOUND in dataset")
        print(f"  (May have been filtered out by coast distance)")
        print()
        
        results.append({
            'city': city_name,
            'status': 'NOT_FOUND',
            'distance_error': None
        })

print("="*80)
print("SUMMARY")
print("="*80)

correct = sum(1 for r in results if r['status'] == 'CORRECT')
wrong = sum(1 for r in results if r['status'] == 'WRONG')
not_found = sum(1 for r in results if r['status'] == 'NOT_FOUND')

print(f"\n  + Correct: {correct}/{len(test_cases)}")
print(f"  X Wrong: {wrong}/{len(test_cases)}")
print(f"  - Not Found: {not_found}/{len(test_cases)}")

if wrong > 0:
    print("\n" + "="*80)
    print("ACTION REQUIRED")
    print("="*80)
    print("\nCities with wrong coordinates need to be fixed.")
    print("The geocoding is still returning incorrect results.")
    print("\nPossible solutions:")
    print("  1. Use more specific HERE API queries (add county/region)")
    print("  2. Manually correct problematic cities")
    print("  3. Use alternative geocoding source")
elif correct == len(test_cases):
    print("\n" + "="*80)
    print("ALL COORDINATES VERIFIED CORRECT!")
    print("="*80)
    print("\nThe geocoding is working properly.")
    print("City halls are in the correct locations.")

print("\n" + "="*80)

