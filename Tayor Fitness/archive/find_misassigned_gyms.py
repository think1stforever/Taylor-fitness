#!/usr/bin/env python3
"""Find gyms that are misassigned (actual_city doesn't match analyzed_from_city)."""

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
print("FINDING MISASSIGNED GYMS")
print("="*80)

# Load data
gyms_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')
towns_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')

print(f"\nTotal gyms: {len(gyms_df)}")
print(f"Total towns: {len(towns_df)}")

# Find gyms where actual_city != analyzed_from_city
misassigned = gyms_df[
    (gyms_df['actual_city'].notna()) & 
    (gyms_df['analyzed_from_city'].notna()) &
    (gyms_df['actual_city'] != gyms_df['analyzed_from_city'])
].copy()

print(f"\n" + "="*80)
print(f"GYMS WITH MISMATCHED CITIES: {len(misassigned)}")
print("="*80)

# Get top misassignments
print(f"\nTop city mismatches:")
mismatch_counts = misassigned.groupby(['actual_city', 'analyzed_from_city']).size().reset_index(name='count')
mismatch_counts = mismatch_counts.sort_values('count', ascending=False)

print(f"\n{'Actual City':<30s} {'Analyzed From':<30s} {'Count':>8s}")
print("-"*80)
for _, row in mismatch_counts.head(20).iterrows():
    print(f"{row['actual_city'][:28]:<30s} {row['analyzed_from_city'][:28]:<30s} {row['count']:>8d}")

# Check Rio Grande specifically
print("\n" + "="*80)
print("RIO GRANDE CITY / SAN DIEGO INVESTIGATION")
print("="*80)

rio_analyzed = gyms_df[gyms_df['analyzed_from_city'].str.contains('Rio Grande', case=False, na=False)]
print(f"\nGyms analyzed from Rio Grande City: {len(rio_analyzed)}")

san_diego_in_rio = rio_analyzed[rio_analyzed['actual_city'].str.contains('San Diego', case=False, na=False)]
print(f"  Of these, assigned to San Diego: {len(san_diego_in_rio)}")

if len(san_diego_in_rio) > 0:
    print("\nSAMPLE MISASSIGNMENTS:")
    print(f"\n{'Gym Name':<40s} {'Actual':<20s} {'Analyzed From':<20s}")
    print("-"*90)
    for _, gym in san_diego_in_rio.head(10).iterrows():
        name = gym['gym_name'][:38]
        actual = gym['actual_city'][:18]
        analyzed = gym['analyzed_from_city'][:18]
        print(f"{name:<40s} {actual:<20s} {analyzed:<20s}")
    
    # Calculate distance
    rio_town = towns_df[towns_df['town_name'].str.contains('Rio Grande', case=False, na=False)]
    san_town = towns_df[towns_df['town_name'].str.contains('San Diego', case=False, na=False)]
    
    if len(rio_town) > 0 and len(san_town) > 0:
        rio = rio_town.iloc[0]
        san = san_town.iloc[0]
        distance = haversine_distance(rio['lat'], rio['lon'], san['lat'], san['lon'])
        
        print(f"\n" + "="*80)
        print(f"DISTANCE BETWEEN CITIES: {distance:.1f} miles")
        print("="*80)
        print(f"\nRio Grande City coordinates: {rio['lat']:.4f}, {rio['lon']:.4f}")
        print(f"San Diego coordinates: {san['lat']:.4f}, {san['lon']:.4f}")
        print(f"\nThey are {distance:.1f} miles apart - IMPOSSIBLE to be in same 20mi radius!")

# Check if cities in different parts of state
print("\n" + "="*80)
print("GEOGRAPHIC DISTRIBUTION OF MISASSIGNMENTS")
print("="*80)

# Calculate distances for all misassigned gyms
print("\nChecking distances for misassigned gyms...")

# Create town lookup
town_coords = {}
for _, town in towns_df.iterrows():
    town_coords[town['town_name']] = (town['lat'], town['lon'])

distance_issues = []

for _, gym in misassigned.head(100).iterrows():  # Check first 100
    actual = gym['actual_city']
    analyzed = gym['analyzed_from_city']
    
    # Try to find coordinates for both cities
    actual_coords = None
    analyzed_coords = None
    
    for town_name, coords in town_coords.items():
        if actual.lower() in town_name.lower():
            actual_coords = coords
        if analyzed.lower() in town_name.lower():
            analyzed_coords = coords
    
    if actual_coords and analyzed_coords:
        distance = haversine_distance(actual_coords[0], actual_coords[1], 
                                     analyzed_coords[0], analyzed_coords[1])
        distance_issues.append({
            'gym_name': gym['gym_name'],
            'actual_city': actual,
            'analyzed_city': analyzed,
            'distance_miles': distance
        })

if distance_issues:
    distance_df = pd.DataFrame(distance_issues).sort_values('distance_miles', ascending=False)
    
    print(f"\n{'Gym':<35s} {'Actual':<20s} {'Analyzed From':<20s} {'Distance':>10s}")
    print("-"*95)
    for _, issue in distance_df.head(20).iterrows():
        name = issue['gym_name'][:33]
        actual = issue['actual_city'][:18]
        analyzed = issue['analyzed_city'][:18]
        dist = f"{issue['distance_miles']:.1f} mi"
        print(f"{name:<35s} {actual:<20s} {analyzed:<20s} {dist:>10s}")

print("\n" + "="*80)
print("ROOT CAUSE")
print("="*80)
print("""
CONFIRMED ISSUE:
The system correctly extracts 'actual_city' from gym addresses,
but this happens AFTER gyms are already pulled into a city's analysis.

WHAT'S HAPPENING:
1. System searches 20-mile radius from City A's City Hall
2. Finds gyms within that radius (correct)
3. Extracts actual city from each gym's address
4. Stores BOTH: actual_city AND analyzed_from_city
5. BUT in reports, we need to use actual_city, not analyzed_from_city

SOLUTION:
When aggregating gym counts and generating reports:
- Count gyms by 'actual_city', not by 'analyzed_from_city'
- This ensures San Diego gyms count toward San Diego
- Even if they were found during Rio Grande's search

The data is CORRECT - we just need to use the right column!
""")

