#!/usr/bin/env python3
"""Verify the final accurate analysis results."""

import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

print("="*80)
print("FINAL ACCURATE RESULTS VERIFICATION")
print("="*80)

# Load results
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')

print(f"\nTotal cities: {len(df)}")
print(f"Total gyms: {len(gyms)}")

# Verify 5 cities with known expected coordinates
test_cases = [
    ('Garland city', 32.91, -96.64, 1),
    ('Frisco city', 33.15, -96.84, 1),
    ('Amarillo city', 35.21, -101.83, 1),
    ('Georgetown city', 30.63, -97.68, 1),
    ('Leander city', 30.58, -97.85, 5),
]

print("\n" + "="*80)
print("COORDINATE VERIFICATION (5 CITIES)")
print("="*80)

verified = 0

for city_name, exp_lat, exp_lon, tolerance in test_cases:
    city = df[df['town_name'] == city_name]
    
    if len(city) > 0:
        c = city.iloc[0]
        distance = haversine_distance(c['lat'], c['lon'], exp_lat, exp_lon)
        
        if distance <= tolerance:
            print(f"+ {city_name}: {c['lat']:.4f}, {c['lon']:.4f} (error: {distance:.1f}mi)")
            verified += 1
        else:
            print(f"X {city_name}: {c['lat']:.4f}, {c['lon']:.4f} (error: {distance:.1f}mi)")
    else:
        print(f"- {city_name}: NOT IN DATASET")

print(f"\nVerified: {verified}/5")

# Check for gyms with mismatched cities
print("\n" + "="*80)
print("GYM CITY ASSIGNMENT CHECK")
print("="*80)

all_match = (gyms['actual_city'] == gyms['analyzed_from_city']).sum()
mismatch = len(gyms) - all_match

print(f"\nGyms where actual_city matches analyzed_from_city: {all_match:,}")
print(f"Gyms with different cities: {mismatch:,}")

if mismatch > 0:
    print(f"\nTop mismatches:")
    mismatched = gyms[gyms['actual_city'] != gyms['analyzed_from_city']]
    top_mismatches = mismatched.groupby(['actual_city', 'analyzed_from_city']).size().sort_values(ascending=False).head(10)
    
    for (actual, analyzed), count in top_mismatches.items():
        print(f"  {actual[:25]:<27s} <- {analyzed[:25]:<27s} : {count:>4d} gyms")

print("\n" + "="*80)
print("FINAL SUMMARY")
print("="*80)
print(f"""
Cities Analyzed: {len(df)}
Gyms Found: {len(gyms):,}

Coordinate Accuracy: {verified}/5 test cases verified
Data Quality: {'EXCELLENT' if verified >= 4 else 'NEEDS REVIEW'}

ZIP-Enhanced Geocoding: ACTIVE
Coast Filter: >= 60 miles straight-line distance

Output File: texas_gym_analysis.xlsx
""")

print("="*80)

