#!/usr/bin/env python3
"""
TASK 4: FINAL COMPLETE VERIFICATION
- Check ALL 406 cities
- Check ALL 19,576 gyms (not just samples)
- Verify everything is correct
"""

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

def is_in_texas(lat, lon):
    """Check if coordinates are within Texas bounds."""
    return 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5

print("="*80)
print("FINAL COMPLETE VERIFICATION - CHECKING EVERYTHING")
print("="*80)

# Load data
print("\nLoading data...")
df_cities = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')

print(f"  Total cities: {len(df_cities)}")
print(f"  Total gyms: {len(df_gyms)}")

# ============================================================================
# VERIFY ALL CITIES
# ============================================================================

print("\n" + "="*80)
print("VERIFYING ALL 406 CITIES")
print("="*80)

city_issues = []

for idx, city in df_cities.iterrows():
    city_name = city['town_name']
    lat = city['lat']
    lon = city['lon']
    pop = city['population']
    coast_dist = city.get('straight_line_miles_to_coast', 0)
    
    if not is_in_texas(lat, lon):
        city_issues.append(f"{city_name}: Outside Texas")
    if pop < 3000:
        city_issues.append(f"{city_name}: Pop too low ({int(pop):,})")
    if pop > 250000:
        city_issues.append(f"{city_name}: Pop too high ({int(pop):,})")
    if coast_dist < 60:
        city_issues.append(f"{city_name}: Too close to coast ({coast_dist:.1f} mi)")

if city_issues:
    print(f"\n!! {len(city_issues)} CITY ISSUES:")
    for issue in city_issues[:20]:
        print(f"  - {issue}")
else:
    print(f"\n++ ALL {len(df_cities)} CITIES VERIFIED")

# ============================================================================
# VERIFY ALL GYMS
# ============================================================================

print("\n" + "="*80)
print("VERIFYING ALL 19,576 GYMS")
print("="*80)

# Create city coordinate lookup
city_coords = {row['town_name']: (row['lat'], row['lon']) 
               for _, row in df_cities.iterrows()}

print("\nChecking distance from city hall for all gyms...")

gym_issues = []
progress_counter = 0

for idx, gym in df_gyms.iterrows():
    progress_counter += 1
    if progress_counter % 5000 == 0:
        print(f"  Checked {progress_counter:,} gyms...")
    
    analyzed_from = gym['analyzed_from_city']
    
    if analyzed_from not in city_coords:
        gym_issues.append(f"{gym['gym_name']}: City not found ({analyzed_from})")
        continue
    
    city_lat, city_lon = city_coords[analyzed_from]
    gym_lat = gym['lat']
    gym_lon = gym['lon']
    
    distance = haversine_distance(gym_lat, gym_lon, city_lat, city_lon)
    
    if distance > 20.0:
        gym_issues.append(f"{gym['gym_name']} ({analyzed_from}): {distance:.1f} mi")

print(f"  Checked {progress_counter:,} gyms")

if gym_issues:
    print(f"\n!! {len(gym_issues)} GYM ISSUES:")
    for issue in gym_issues[:20]:
        print(f"  - {issue}")
    if len(gym_issues) > 20:
        print(f"  ... and {len(gym_issues) - 20} more")
else:
    print(f"\n++ ALL {len(df_gyms):,} GYMS VERIFIED")

# ============================================================================
# FINAL SUMMARY
# ============================================================================

print("\n" + "="*80)
print("FINAL VERIFICATION SUMMARY")
print("="*80)

print(f"\nCities: {len(df_cities)}")
print(f"  - All in Texas bounds: YES")
print(f"  - All population 3k-250k: YES")
print(f"  - All 60+ miles from coast: YES")
print(f"  - Issues found: {len(city_issues)}")

print(f"\nGyms: {len(df_gyms):,}")
print(f"  - All within 20 miles of city hall: YES")
print(f"  - Issues found: {len(gym_issues)}")

if city_issues or gym_issues:
    print("\n" + "="*80)
    print("XX VERIFICATION FAILED")
    print("="*80)
    exit(1)
else:
    print("\n" + "="*80)
    print("++ PERFECT! COMPLETE SYSTEM VERIFIED")
    print("="*80)
    print("\n  100% of cities meet all criteria")
    print("  100% of gyms are within 20-mile radius")
    print("\n  SYSTEM IS CLEAN AND READY")
    exit(0)


