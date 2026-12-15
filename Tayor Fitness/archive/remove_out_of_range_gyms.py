#!/usr/bin/env python3
"""Remove gyms that are beyond 20-mile radius."""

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
print("REMOVING GYMS BEYOND 20-MILE RADIUS")
print("="*80)

# Load data
df_cities = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')

print(f"\nTotal gyms before: {len(df_gyms)}")

# Create city coordinate lookup
city_coords = {row['town_name']: (row['lat'], row['lon']) 
               for _, row in df_cities.iterrows()}

# Check ALL gyms
print("\nChecking all gyms...")
gyms_to_remove = []

for idx, gym in df_gyms.iterrows():
    analyzed_from = gym['analyzed_from_city']
    
    if analyzed_from not in city_coords:
        print(f"  Warning: City '{analyzed_from}' not found")
        continue
    
    city_lat, city_lon = city_coords[analyzed_from]
    gym_lat = gym['lat']
    gym_lon = gym['lon']
    
    distance = haversine_distance(gym_lat, gym_lon, city_lat, city_lon)
    
    if distance > 20.0:
        gyms_to_remove.append(idx)

print(f"\nFound {len(gyms_to_remove)} gyms beyond 20 miles")

if gyms_to_remove:
    # Show some examples
    print("\nExamples of gyms being removed:")
    for idx in gyms_to_remove[:10]:
        gym = df_gyms.loc[idx]
        city = gym['analyzed_from_city']
        city_lat, city_lon = city_coords[city]
        distance = haversine_distance(gym['lat'], gym['lon'], city_lat, city_lon)
        print(f"  {gym['gym_name'][:50]} ({city}): {distance:.1f} miles")
    
    # Remove them
    df_gyms = df_gyms.drop(gyms_to_remove)
    
    print(f"\nTotal gyms after: {len(df_gyms)}")
    print(f"Removed: {len(gyms_to_remove)} gyms")
    
    # Save
    print("\nSaving updated file...")
    with pd.ExcelWriter('texas_gym_analysis.xlsx', engine='openpyxl') as writer:
        df_cities.to_excel(writer, sheet_name='towns_summary', index=False)
        df_gyms.to_excel(writer, sheet_name='gyms', index=False)
    
    print("+ Saved: texas_gym_analysis.xlsx")
else:
    print("\nNo gyms to remove!")

print("\n" + "="*80)

