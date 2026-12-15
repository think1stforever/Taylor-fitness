#!/usr/bin/env python3
"""Check for duplicate city names that might be causing confusion."""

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
print("CHECKING FOR DUPLICATE/SIMILAR CITY NAMES")
print("="*80)

# Load towns
towns_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')

print(f"\nTotal towns: {len(towns_df)}")

# Check for "Rio Grande" cities
print("\n" + "="*80)
print("CITIES WITH 'RIO GRANDE' IN NAME")
print("="*80)

rio_cities = towns_df[towns_df['town_name'].str.contains('Rio Grande', case=False, na=False)]
print(f"\nFound {len(rio_cities)} cities:")
for _, city in rio_cities.iterrows():
    print(f"\n  {city['town_name']}")
    print(f"    Coordinates: {city['lat']:.4f}, {city['lon']:.4f}")
    print(f"    Population: {city.get('population', 'N/A')}")

# Check for "San Diego" cities  
print("\n" + "="*80)
print("CITIES WITH 'SAN DIEGO' IN NAME")
print("="*80)

san_cities = towns_df[towns_df['town_name'].str.contains('San Diego', case=False, na=False)]
print(f"\nFound {len(san_cities)} cities:")
for _, city in san_cities.iterrows():
    print(f"\n  {city['town_name']}")
    print(f"    Coordinates: {city['lat']:.4f}, {city['lon']:.4f}")
    print(f"    Population: {city.get('population', 'N/A')}")

# Calculate distance between all combinations
if len(rio_cities) > 0 and len(san_cities) > 0:
    print("\n" + "="*80)
    print("DISTANCES BETWEEN RIO GRANDE AND SAN DIEGO CITIES")
    print("="*80)
    
    for _, rio in rio_cities.iterrows():
        for _, san in san_cities.iterrows():
            dist = haversine_distance(rio['lat'], rio['lon'], san['lat'], san['lon'])
            print(f"\n  {rio['town_name']} -> {san['town_name']}: {dist:.1f} miles")

# Now check the gyms
print("\n" + "="*80)
print("CHECKING GYMS DATA")
print("="*80)

gyms_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')

# Find gyms where analyzed_from = Rio Grande
rio_analyzed = gyms_df[gyms_df['analyzed_from_city'].str.contains('Rio Grande', case=False, na=False)]
print(f"\nGyms analyzed from Rio Grande cities: {len(rio_analyzed)}")

# Check their actual cities
actual_cities = rio_analyzed['actual_city'].value_counts()
print(f"\nActual cities of these gyms:")
for city, count in actual_cities.head(20).items():
    print(f"  {city}: {count} gyms")

# Find the San Diego gyms specifically
san_diego_gyms = rio_analyzed[rio_analyzed['actual_city'].str.contains('San Diego', case=False, na=False)]

if len(san_diego_gyms) > 0:
    print(f"\n" + "="*80)
    print(f"FOUND {len(san_diego_gyms)} GYMS: actual_city=San Diego, analyzed_from=Rio Grande")
    print("="*80)
    
    print("\nSample gyms:")
    for _, gym in san_diego_gyms.head(5).iterrows():
        print(f"\n  Gym: {gym['gym_name']}")
        print(f"    Address: {gym['address']}")
        print(f"    Actual city: {gym['actual_city']}")
        print(f"    Analyzed from: {gym['analyzed_from_city']}")
        print(f"    Coordinates: {gym['lat']:.4f}, {gym['lon']:.4f}")
        
        # Calculate distance from Rio Grande cities
        for _, rio in rio_cities.iterrows():
            dist = haversine_distance(rio['lat'], rio['lon'], gym['lat'], gym['lon'])
            print(f"    Distance from {rio['town_name']}: {dist:.1f} miles")
else:
    print(f"\nNo gyms found with actual_city containing 'San Diego' from Rio Grande search")

# Check the reverse - gyms analyzed from San Diego
print("\n" + "="*80)
print("REVERSE CHECK: GYMS ANALYZED FROM SAN DIEGO")
print("="*80)

san_analyzed = gyms_df[gyms_df['analyzed_from_city'].str.contains('San Diego', case=False, na=False)]
print(f"\nGyms analyzed from San Diego cities: {len(san_analyzed)}")

if len(san_analyzed) > 0:
    actual_from_san = san_analyzed['actual_city'].value_counts()
    print(f"\nActual cities of these gyms:")
    for city, count in actual_from_san.head(10).items():
        print(f"  {city}: {count} gyms")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)
print("""
If gyms in San Diego are showing analyzed_from_city = Rio Grande,
but the cities are 400+ miles apart, then either:

1. There are MULTIPLE cities with similar names
2. There's a bug in the city name extraction
3. The coordinates are wrong for one of the cities

Let's see what the investigation above reveals...
""")

