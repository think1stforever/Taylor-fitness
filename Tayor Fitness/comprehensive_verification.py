#!/usr/bin/env python3
"""Comprehensive verification of 50 cities and 250 gyms."""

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

def get_expected_region(city_name):
    """Get expected region for a city."""
    city_lower = city_name.lower()
    
    # Panhandle
    if any(name in city_lower for name in ['amarillo', 'lubbock', 'pampa', 'borger', 'dumas']):
        return (34.0, 36.5, -104.0, -100.0, 'Texas Panhandle')
    # West Texas
    elif any(name in city_lower for name in ['el paso', 'alpine', 'midland', 'odessa', 'pecos', 'fort stockton']):
        return (29.5, 32.5, -106.5, -101.5, 'West Texas')
    # DFW
    elif any(name in city_lower for name in ['dallas', 'fort worth', 'arlington', 'plano', 'frisco', 'mckinney', 
                                               'denton', 'garland', 'irving', 'carrollton', 'richardson', 'allen',
                                               'lewisville', 'flower mound', 'grapevine', 'southlake', 'little elm']):
        return (32.3, 33.5, -97.5, -96.3, 'North Texas / DFW')
    # Austin area
    elif any(name in city_lower for name in ['austin', 'georgetown', 'round rock', 'cedar park', 'pflugerville',
                                               'leander', 'san marcos', 'kyle', 'buda', 'waco', 'temple', 'killeen']):
        return (30.0, 31.8, -98.5, -97.0, 'Central Texas / Austin')
    # San Antonio area
    elif any(name in city_lower for name in ['san antonio', 'selma', 'schertz', 'universal city', 'live oak']):
        return (29.2, 29.9, -98.9, -98.0, 'San Antonio area')
    # South Texas / Border
    elif any(name in city_lower for name in ['laredo', 'mcallen', 'brownsville', 'edinburg', 
                                               'pharr', 'mission', 'san diego', 'eagle pass', 'del rio', 'uvalde']):
        return (26.0, 29.8, -100.0, -97.4, 'South Texas / Border')
    # East Texas
    elif any(name in city_lower for name in ['tyler', 'longview', 'texarkana', 'marshall', 'nacogdoches', 'lufkin']):
        return (31.5, 33.5, -95.5, -94.0, 'East Texas')
    # Houston area
    elif any(name in city_lower for name in ['houston', 'pasadena', 'pearland', 'sugar land', 'league city',
                                               'baytown', 'spring', 'beaumont', 'port arthur', 'galveston', 'tomball']):
        return (29.0, 30.5, -95.8, -94.4, 'Southeast Texas / Houston')
    else:
        return (25.5, 36.5, -106.5, -93.5, 'Texas (general)')

print("="*80)
print("COMPREHENSIVE VERIFICATION: 50 CITIES + 250 GYMS")
print("="*80)

# Load data
print("\nLoading data...")
df_cities = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')

print(f"  Total cities: {len(df_cities)}")
print(f"  Total gyms: {len(df_gyms)}")

# ============================================================================
# PART 1: VERIFY 50 RANDOM CITIES
# ============================================================================

print("\n" + "="*80)
print("PART 1: VERIFYING 50 RANDOM CITIES")
print("="*80)

random.seed(42)
sample_size = min(50, len(df_cities))
city_indices = random.sample(range(len(df_cities)), sample_size)
sample_cities = df_cities.iloc[city_indices].copy()

city_correct = 0
city_suspicious = 0
city_wrong = 0

print(f"\nVerifying {sample_size} random cities...\n")

for idx, city in sample_cities.iterrows():
    city_name = city['town_name']
    lat = city['lat']
    lon = city['lon']
    
    min_lat, max_lat, min_lon, max_lon, region_name = get_expected_region(city_name)
    
    in_region = (min_lat <= lat <= max_lat) and (min_lon <= lon <= max_lon)
    
    if in_region:
        status = "+"
        city_correct += 1
    else:
        lat_diff = min(abs(lat - min_lat), abs(lat - max_lat))
        lon_diff = min(abs(lon - min_lon), abs(lon - max_lon))
        
        if lat_diff < 1.0 and lon_diff < 1.0:
            status = "~"
            city_suspicious += 1
        else:
            status = "X"
            city_wrong += 1
    
    print(f"{status} {city_name:<30s} {lat:>8.4f}, {lon:>9.4f} | {region_name}")

print(f"\nCity Verification Summary:")
print(f"  + Correct: {city_correct}/{sample_size} ({city_correct/sample_size*100:.1f}%)")
print(f"  ~ Acceptable: {city_suspicious}/{sample_size}")
print(f"  X Wrong: {city_wrong}/{sample_size}")

# ============================================================================
# PART 2: VERIFY 250 RANDOM GYMS
# ============================================================================

print("\n" + "="*80)
print("PART 2: VERIFYING 250 RANDOM GYMS")
print("="*80)

# Get city coordinates for lookup
city_coords = {row['town_name']: (row['lat'], row['lon']) 
               for _, row in df_cities.iterrows()}

# Sample 250 gyms from cities we sampled
sample_city_names = sample_cities['town_name'].tolist()
gyms_from_sample_cities = df_gyms[df_gyms['analyzed_from_city'].isin(sample_city_names)]

print(f"\nTotal gyms from sampled cities: {len(gyms_from_sample_cities)}")

gym_sample_size = min(250, len(gyms_from_sample_cities))
if len(gyms_from_sample_cities) < 250:
    print(f"  Note: Only {len(gyms_from_sample_cities)} gyms available from sampled cities")
    
gym_indices = random.sample(range(len(gyms_from_sample_cities)), gym_sample_size)
sample_gyms = gyms_from_sample_cities.iloc[gym_indices].copy()

print(f"Verifying {gym_sample_size} random gyms...\n")

gym_correct = 0
gym_wrong = 0
distance_issues = []

for idx, gym in sample_gyms.iterrows():
    gym_name = gym['gym_name']
    gym_lat = gym['lat']
    gym_lon = gym['lon']
    analyzed_from = gym['analyzed_from_city']
    
    # Get city hall coordinates
    if analyzed_from in city_coords:
        city_lat, city_lon = city_coords[analyzed_from]
        
        # Calculate distance
        distance = haversine_distance(gym_lat, gym_lon, city_lat, city_lon)
        
        if distance <= 20.1:  # Allow small rounding error
            status = "+"
            gym_correct += 1
        else:
            status = "X"
            gym_wrong += 1
            distance_issues.append({
                'gym': gym_name,
                'city': analyzed_from,
                'distance': distance
            })
        
        # Print first 30 gyms
        if len([g for _, g in sample_gyms.head(30).iterrows()]) >= idx - sample_gyms.index[0]:
            print(f"{status} {gym_name[:40]:<40s} | {analyzed_from[:20]:<20s} | {distance:>5.1f} mi")
    else:
        print(f"? {gym_name[:40]:<40s} | {analyzed_from[:20]:<20s} | City not found")

if len(sample_gyms) > 30:
    print(f"... and {len(sample_gyms) - 30} more gyms verified")

print(f"\nGym Verification Summary:")
print(f"  + Within 20 miles: {gym_correct}/{gym_sample_size} ({gym_correct/gym_sample_size*100:.1f}%)")
print(f"  X Beyond 20 miles: {gym_wrong}/{gym_sample_size}")

if distance_issues:
    print(f"\nGyms beyond 20-mile radius:")
    for issue in distance_issues[:10]:
        print(f"  - {issue['gym'][:50]} ({issue['city']}): {issue['distance']:.1f} miles")
    if len(distance_issues) > 10:
        print(f"  ... and {len(distance_issues) - 10} more")

# ============================================================================
# OVERALL SUMMARY
# ============================================================================

print("\n" + "="*80)
print("OVERALL VERIFICATION SUMMARY")
print("="*80)

city_accuracy = (city_correct + city_suspicious) / sample_size * 100
gym_accuracy = gym_correct / gym_sample_size * 100

print(f"\nCities: {city_accuracy:.1f}% accurate ({city_correct + city_suspicious}/{sample_size})")
print(f"Gyms: {gym_accuracy:.1f}% within radius ({gym_correct}/{gym_sample_size})")

if city_accuracy >= 95 and gym_accuracy >= 95:
    print("\n++ EXCELLENT! Both cities and gyms verified successfully.")
elif city_accuracy >= 90 and gym_accuracy >= 90:
    print("\n+ GOOD! Minor issues detected but overall accurate.")
else:
    print("\nX ISSUES DETECTED! Review needed.")

print("\n" + "="*80)

