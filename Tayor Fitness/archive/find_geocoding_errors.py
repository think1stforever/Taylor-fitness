#!/usr/bin/env python3
"""Find cities with potentially wrong geocoding by checking for suspicious patterns."""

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
print("FINDING GEOCODING ERRORS")
print("="*80)

# Load data
towns_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')
gyms_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')

print(f"\nAnalyzing {len(towns_df)} towns and {len(gyms_df)} gyms...")

# Strategy: If a town's gyms are mostly in a DIFFERENT city, the coordinates are probably wrong
suspicious_towns = []

for _, town in towns_df.iterrows():
    town_name = town['town_name']
    
    # Get gyms analyzed from this town
    town_gyms = gyms_df[gyms_df['analyzed_from_city'] == town_name]
    
    if len(town_gyms) == 0:
        continue
    
    # Count actual cities
    actual_cities = town_gyms['actual_city'].value_counts()
    
    # If most gyms are NOT in the analyzing city, that's suspicious
    gyms_in_own_city = actual_cities.get(town_name.replace(' city', '').replace(' town', ''), 0)
    total_gyms = len(town_gyms)
    
    if total_gyms >= 5:  # Only check cities with enough gyms
        pct_in_own_city = (gyms_in_own_city / total_gyms) * 100
        
        if pct_in_own_city < 50:  # Less than half in own city
            top_actual_city = actual_cities.index[0] if len(actual_cities) > 0 else "Unknown"
            top_actual_count = actual_cities.iloc[0] if len(actual_cities) > 0 else 0
            
            suspicious_towns.append({
                'town_name': town_name,
                'lat': town['lat'],
                'lon': town['lon'],
                'total_gyms': total_gyms,
                'gyms_in_own_city': gyms_in_own_city,
                'pct_in_own_city': pct_in_own_city,
                'top_actual_city': top_actual_city,
                'top_actual_count': top_actual_count
            })

print(f"\n" + "="*80)
print(f"SUSPICIOUS GEOCODING: {len(suspicious_towns)} cities")
print("="*80)
print("\nCities where most gyms are in a DIFFERENT city than expected:")
print(f"\n{'Town (Coordinates)':<45s} {'Gyms':>6s} {'In Own':>8s} {'Top Actual City':>20s} {'Count':>6s}")
print("-"*95)

for town in sorted(suspicious_towns, key=lambda x: x['pct_in_own_city']):
    name_coords = f"{town['town_name'][:30]} ({town['lat']:.2f},{town['lon']:.2f})"
    print(f"{name_coords:<45s} {town['total_gyms']:>6d} {town['pct_in_own_city']:>7.1f}% {town['top_actual_city'][:18]:>20s} {town['top_actual_count']:>6d}")

# Special case: Rio Grande City
print("\n" + "="*80)
print("RIO GRANDE CITY DETAILED ANALYSIS")
print("="*80)

rio_town = towns_df[towns_df['town_name'].str.contains('Rio Grande', case=False)]
if len(rio_town) > 0:
    rio = rio_town.iloc[0]
    print(f"\nRio Grande City city:")
    print(f"  Coordinates in dataset: {rio['lat']:.4f}, {rio['lon']:.4f}")
    print(f"  Population: {rio.get('population', 'N/A')}")
    
    rio_gyms = gyms_df[gyms_df['analyzed_from_city'] == 'Rio Grande City city']
    print(f"\n  Gyms found: {len(rio_gyms)}")
    
    if len(rio_gyms) > 0:
        actual_cities = rio_gyms['actual_city'].value_counts()
        print(f"\n  Actual cities of these gyms:")
        for city, count in actual_cities.items():
            print(f"    {city}: {count} gyms")
    
    # Check where REAL Rio Grande City gyms ended up
    real_rio_gyms = gyms_df[gyms_df['actual_city'].str.contains('Rio Grande', case=False, na=False)]
    print(f"\n  Gyms with 'Rio Grande' in actual_city: {len(real_rio_gyms)}")
    
    if len(real_rio_gyms) > 0:
        analyzed_from = real_rio_gyms['analyzed_from_city'].value_counts()
        print(f"\n  These gyms were found by:")
        for city, count in analyzed_from.head(5).items():
            print(f"    {city}: {count} gyms")

print("\n" + "="*80)
print("SOLUTION")
print("="*80)
print("""
IMMEDIATE FIX NEEDED:
1. Re-geocode cities with suspicious patterns
2. Verify coordinates against known locations
3. Re-run gym analysis for corrected cities

RECOMMENDED APPROACH:
Use multiple geocoding sources:
- HERE Geocoding API (we already have key)
- Google Geocoding API
- Census Bureau coordinates (if available)
- Cross-validate between sources

For Rio Grande City specifically:
- Current (WRONG): 31.8274, -102.3537
- Should be: ~26.38, -98.82 (near Mexican border)
- Verify with: https://www.google.com/maps/place/Rio+Grande+City,+TX
""")

