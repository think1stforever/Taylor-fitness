#!/usr/bin/env python3
"""Verify actual distances from gyms to their analyzing city."""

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

print("="*80)
print("VERIFYING ACTUAL GYM DISTANCES FROM ANALYZING CITIES")
print("="*80)

# Load data
gyms_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')
towns_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')

print(f"\nLoaded {len(gyms_df)} gyms and {len(towns_df)} towns")

# Create town lookup
town_coords = {}
for _, town in towns_df.iterrows():
    town_coords[town['town_name']] = {
        'lat': town['lat'],
        'lon': town['lon']
    }

# Calculate distances
print("\nCalculating distances...")
distances = []

for idx, gym in gyms_df.iterrows():
    analyzed_from = gym['analyzed_from_city']
    
    if analyzed_from in town_coords:
        town = town_coords[analyzed_from]
        distance = haversine_distance(
            gym['lat'], gym['lon'],
            town['lat'], town['lon']
        )
        distances.append({
            'gym_name': gym['gym_name'],
            'actual_city': gym['actual_city'],
            'analyzed_from': analyzed_from,
            'distance': distance,
            'gym_lat': gym['lat'],
            'gym_lon': gym['lon']
        })
    
    if (idx + 1) % 5000 == 0:
        print(f"  Processed {idx + 1}/{len(gyms_df)} gyms...")

dist_df = pd.DataFrame(distances)

print("\n" + "="*80)
print("DISTANCE DISTRIBUTION")
print("="*80)

# Statistics
print(f"\nDistance statistics:")
print(f"  Mean: {dist_df['distance'].mean():.2f} miles")
print(f"  Median: {dist_df['distance'].median():.2f} miles")
print(f"  Max: {dist_df['distance'].max():.2f} miles")
print(f"  Min: {dist_df['distance'].min():.2f} miles")

# Distribution
print(f"\nDistance distribution:")
bins = [0, 5, 10, 15, 20, 25, 50, 100, 500]
labels = ['0-5mi', '5-10mi', '10-15mi', '15-20mi', '20-25mi', '25-50mi', '50-100mi', '>100mi']
dist_df['bin'] = pd.cut(dist_df['distance'], bins=bins, labels=labels)

for label in labels:
    count = (dist_df['bin'] == label).sum()
    pct = count / len(dist_df) * 100
    print(f"  {label:10s}: {count:6,} ({pct:5.1f}%)")

# Find gyms beyond 20 miles
beyond_20 = dist_df[dist_df['distance'] > 20].copy()

print("\n" + "="*80)
print(f"GYMS BEYOND 20 MILES: {len(beyond_20)} ({len(beyond_20)/len(dist_df)*100:.1f}%)")
print("="*80)

if len(beyond_20) > 0:
    print("\nTop 20 furthest gyms:")
    beyond_20_sorted = beyond_20.sort_values('distance', ascending=False)
    
    print(f"\n{'Gym Name':<35s} {'Actual City':<20s} {'Analyzed From':<20s} {'Distance':>10s}")
    print("-"*95)
    
    for _, gym in beyond_20_sorted.head(20).iterrows():
        name = gym['gym_name'][:33]
        actual = str(gym['actual_city'])[:18]
        analyzed = gym['analyzed_from'][:18]
        dist = f"{gym['distance']:.1f} mi"
        print(f"{name:<35s} {actual:<20s} {analyzed:<20s} {dist:>10s}")
    
    # Check for specific cases
    print("\n" + "="*80)
    print("CHECKING RIO GRANDE / SAN DIEGO")
    print("="*80)
    
    rio_gyms = beyond_20[beyond_20['analyzed_from'].str.contains('Rio Grande', case=False, na=False)]
    print(f"\nRio Grande City gyms beyond 20 miles: {len(rio_gyms)}")
    
    if len(rio_gyms) > 0:
        print("\nSample:")
        for _, gym in rio_gyms.head(10).iterrows():
            print(f"  {gym['gym_name'][:40]}: {gym['actual_city']} - {gym['distance']:.1f} mi")
    
    # Save for investigation
    beyond_20_sorted.to_csv('gyms_beyond_20_miles.csv', index=False)
    print(f"\n\nSaved detailed report: gyms_beyond_20_miles.csv")

print("\n" + "="*80)
print("POTENTIAL CAUSES")
print("="*80)
print("""
If gyms are showing up >20 miles from analyzing city, possible causes:

1. DATA CONTAMINATION:
   - Gyms from previous runs with different parameters
   - Cache files not cleared between runs
   - Multiple cities' gyms merged incorrectly

2. API ISSUES:
   - HERE API returned gyms outside requested 20-mile radius
   - API query included wrong center point
   - Coordinate transformation errors

3. COORDINATE ERRORS:
   - City Hall coordinates wrong in dataset
   - Gym coordinates incorrect from API
   - Wrong city matched to wrong coordinates

4. DEDUPLICATION ARTIFACTS:
   - Same gym found by multiple cities
   - Not properly filtered to 20-mile radius after merging

VERIFICATION NEEDED:
Check if the script actually filters gyms to 20-mile radius
OR if it just pulls everything and assumes it's within 20 miles.
""")

print("\n" + "="*80)
print("RECOMMENDATION")
print("="*80)
print("""
ACTION NEEDED:
1. Clear all cache files
2. Re-run analysis with strict 20-mile filtering
3. Add validation step: reject any gym >20 miles from city hall
4. Log warnings when gyms fall outside expected radius
""")


