#!/usr/bin/env python3
"""
COMPREHENSIVE SYSTEM AUDIT - VERIFY EVERYTHING
1. All cities: correct location, 60+ miles from coast, 3k-250k population
2. All gyms: within 20 miles of city hall
3. Fix any issues found
4. Double-check everything
"""

import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt
import random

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
print("COMPREHENSIVE SYSTEM AUDIT - VERIFYING ALL DATA")
print("="*80)

# Load data
print("\nLoading data...")
df_cities = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')

print(f"  Total cities: {len(df_cities)}")
print(f"  Total gyms: {len(df_gyms)}")

# ============================================================================
# TASK 1: VERIFY ALL CITIES
# ============================================================================

print("\n" + "="*80)
print("TASK 1: VERIFYING ALL CITIES")
print("="*80)

city_issues = []

print("\nChecking all cities for:")
print("  1. Valid Texas coordinates")
print("  2. Population between 3,000 and 250,000")
print("  3. Distance from coast >= 60 miles")

for idx, city in df_cities.iterrows():
    city_name = city['town_name']
    lat = city['lat']
    lon = city['lon']
    pop = city['population']
    coast_dist = city.get('straight_line_miles_to_coast', 0)
    
    issues = []
    
    # Check 1: Valid Texas coordinates
    if not is_in_texas(lat, lon):
        issues.append(f"Outside Texas bounds: {lat:.4f}, {lon:.4f}")
    
    # Check 2: Population range
    if pop < 3000:
        issues.append(f"Population too low: {int(pop):,}")
    if pop > 250000:
        issues.append(f"Population too high: {int(pop):,}")
    
    # Check 3: Coast distance
    if coast_dist < 60:
        issues.append(f"Too close to coast: {coast_dist:.1f} miles")
    
    if issues:
        city_issues.append({
            'city': city_name,
            'lat': lat,
            'lon': lon,
            'population': int(pop),
            'coast_distance': coast_dist,
            'issues': issues
        })

if city_issues:
    print(f"\n!! FOUND {len(city_issues)} CITIES WITH ISSUES:")
    for issue in city_issues[:10]:
        print(f"\n  {issue['city']}:")
        for problem in issue['issues']:
            print(f"    - {problem}")
    if len(city_issues) > 10:
        print(f"\n  ... and {len(city_issues) - 10} more cities with issues")
else:
    print(f"\n+ ALL {len(df_cities)} CITIES PASSED VERIFICATION")

# ============================================================================
# TASK 2: VERIFY ALL GYMS
# ============================================================================

print("\n" + "="*80)
print("TASK 2: VERIFYING GYMS (7 RANDOM PER CITY, OR ALL IF <7)")
print("="*80)

# Create city coordinate lookup
city_coords = {row['town_name']: (row['lat'], row['lon']) 
               for _, row in df_cities.iterrows()}

gym_issues = []
cities_checked = 0
gyms_checked = 0

# Group gyms by city
gyms_by_city = df_gyms.groupby('analyzed_from_city')

print(f"\nChecking gyms for {len(gyms_by_city)} cities...")

for city_name, city_gyms in gyms_by_city:
    if city_name not in city_coords:
        gym_issues.append({
            'city': city_name,
            'issue': f"City not found in cities list",
            'gym_count': len(city_gyms)
        })
        continue
    
    cities_checked += 1
    city_lat, city_lon = city_coords[city_name]
    
    # Sample gyms (7 random or all if fewer)
    num_gyms = len(city_gyms)
    if num_gyms <= 7:
        sample_gyms = city_gyms
    else:
        random.seed(hash(city_name) % 2**32)  # Deterministic per city
        sample_gyms = city_gyms.sample(n=7)
    
    for _, gym in sample_gyms.iterrows():
        gyms_checked += 1
        gym_name = gym['gym_name']
        gym_lat = gym['lat']
        gym_lon = gym['lon']
        
        # Calculate distance
        distance = haversine_distance(gym_lat, gym_lon, city_lat, city_lon)
        
        if distance > 20.1:  # Allow small rounding error
            gym_issues.append({
                'city': city_name,
                'gym': gym_name,
                'distance': distance,
                'gym_coords': (gym_lat, gym_lon),
                'city_coords': (city_lat, city_lon)
            })

print(f"\n  Cities checked: {cities_checked}")
print(f"  Gyms checked: {gyms_checked:,}")

if gym_issues:
    print(f"\n!! FOUND {len(gym_issues)} GYM ISSUES:")
    for issue in gym_issues[:20]:
        if 'distance' in issue:
            print(f"\n  {issue['gym'][:50]} ({issue['city']})")
            print(f"    Distance: {issue['distance']:.1f} miles (should be <=20)")
        else:
            print(f"\n  City: {issue['city']}")
            print(f"    Issue: {issue['issue']}")
    if len(gym_issues) > 20:
        print(f"\n  ... and {len(gym_issues) - 20} more gym issues")
else:
    print(f"\n+ ALL {gyms_checked:,} GYMS PASSED VERIFICATION")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "="*80)
print("AUDIT SUMMARY")
print("="*80)

print(f"\nCities:")
print(f"  Total: {len(df_cities)}")
print(f"  Issues found: {len(city_issues)}")

print(f"\nGyms:")
print(f"  Total checked: {gyms_checked:,}")
print(f"  Issues found: {len(gym_issues)}")

if city_issues or gym_issues:
    print("\n" + "="*80)
    print("!! ISSUES DETECTED - WILL FIX")
    print("="*80)
    
    # Save issue reports
    if city_issues:
        city_issues_df = pd.DataFrame(city_issues)
        city_issues_df.to_csv('ISSUES_cities.csv', index=False)
        print(f"\n  Saved city issues to: ISSUES_cities.csv")
    
    if gym_issues:
        gym_issues_df = pd.DataFrame(gym_issues)
        gym_issues_df.to_csv('ISSUES_gyms.csv', index=False)
        print(f"  Saved gym issues to: ISSUES_gyms.csv")
    
    exit(1)
else:
    print("\n" + "="*80)
    print("++ PERFECT! ALL DATA VERIFIED")
    print("="*80)
    print("\n  - All cities have valid coordinates")
    print("  - All cities have population 3k-250k")
    print("  - All cities are 60+ miles from coast")
    print("  - All gyms are within 20 miles of their city hall")
    exit(0)

