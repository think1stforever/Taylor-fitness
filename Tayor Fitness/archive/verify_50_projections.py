#!/usr/bin/env python3
"""Verify 50 random cities in projections spreadsheet have correct coordinates."""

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
    """Get expected region for a city based on known geography."""
    # Define expected regions for Texas cities
    # Format: (min_lat, max_lat, min_lon, max_lon, description)
    
    city_lower = city_name.lower()
    
    # Panhandle cities
    if any(name in city_lower for name in ['amarillo', 'lubbock', 'pampa', 'borger', 'dumas']):
        return (34.0, 36.5, -104.0, -100.0, 'Texas Panhandle')
    
    # West Texas
    elif any(name in city_lower for name in ['el paso', 'alpine', 'midland', 'odessa', 'pecos', 'fort stockton']):
        return (29.5, 32.5, -106.5, -101.5, 'West Texas')
    
    # North Texas / DFW
    elif any(name in city_lower for name in ['dallas', 'fort worth', 'arlington', 'plano', 'frisco', 'mckinney', 
                                               'denton', 'garland', 'irving', 'carrollton', 'richardson', 'allen',
                                               'lewisville', 'flower mound', 'grapevine', 'southlake', 'waxahachie']):
        return (32.3, 33.5, -97.5, -96.3, 'North Texas / DFW Metroplex')
    
    # Central Texas / Austin area
    elif any(name in city_lower for name in ['austin', 'georgetown', 'round rock', 'cedar park', 'pflugerville',
                                               'leander', 'san marcos', 'kyle', 'buda', 'waco', 'temple', 'killeen']):
        return (30.0, 31.8, -98.5, -97.0, 'Central Texas / Austin-Waco area')
    
    # South Texas / Border
    elif any(name in city_lower for name in ['san antonio', 'laredo', 'mcallen', 'brownsville', 'edinburg', 
                                               'pharr', 'mission', 'san diego', 'eagle pass', 'del rio', 'uvalde']):
        return (26.0, 29.8, -100.0, -97.4, 'South Texas / Border Region')
    
    # East Texas
    elif any(name in city_lower for name in ['tyler', 'longview', 'texarkana', 'marshall', 'nacogdoches', 'lufkin']):
        return (31.5, 33.5, -95.5, -94.0, 'East Texas')
    
    # Southeast / Houston area
    elif any(name in city_lower for name in ['houston', 'pasadena', 'pearland', 'sugar land', 'league city',
                                               'baytown', 'beaumont', 'port arthur', 'galveston']):
        return (29.0, 30.5, -95.8, -94.4, 'Southeast Texas / Houston area')
    
    # Default: anywhere in Texas
    else:
        return (25.5, 36.5, -106.5, -93.5, 'Texas (general)')

print("="*80)
print("VERIFYING 50 RANDOM CITIES IN PROJECTIONS SPREADSHEET")
print("="*80)

# Load data from projections spreadsheet
print("\nLoading projections spreadsheet...")
try:
    df = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='towns_with_projections')
    print(f"  Loaded from 'towns_with_projections' sheet")
except:
    try:
        df = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name=0)
        print(f"  Loaded from first sheet")
    except Exception as e:
        print(f"  ERROR: Could not load projections file: {e}")
        exit(1)

# Check what column names are available for city name and coordinates
print(f"\nTotal cities in dataset: {len(df)}")
print(f"\nAvailable columns (first 20):")
for i, col in enumerate(df.columns[:20], 1):
    print(f"  {i}. {col}")

# Determine column names (handle variations)
city_col = None
for col in ['town_name', 'city_name', 'City', 'city']:
    if col in df.columns:
        city_col = col
        break

lat_col = None
for col in ['lat', 'latitude', 'Lat', 'Latitude']:
    if col in df.columns:
        lat_col = col
        break

lon_col = None
for col in ['lon', 'longitude', 'Lon', 'Longitude', 'lng']:
    if col in df.columns:
        lon_col = col
        break

if not city_col or not lat_col or not lon_col:
    print(f"\nERROR: Could not find required columns!")
    print(f"  City column: {city_col}")
    print(f"  Lat column: {lat_col}")
    print(f"  Lon column: {lon_col}")
    exit(1)

print(f"\nUsing columns:")
print(f"  City: {city_col}")
print(f"  Lat: {lat_col}")
print(f"  Lon: {lon_col}")

# Filter out cities with missing coordinates
df_valid = df[df[lat_col].notna() & df[lon_col].notna()].copy()
print(f"\nCities with valid coordinates: {len(df_valid)}")

# Select 50 random cities
random.seed(42)  # For reproducibility
sample_size = min(50, len(df_valid))
sample_indices = random.sample(range(len(df_valid)), sample_size)
sample_cities = df_valid.iloc[sample_indices].copy()

print(f"Randomly selected {sample_size} cities for verification\n")

print("="*80)
print("COORDINATE VERIFICATION")
print("="*80)

correct_count = 0
suspicious_count = 0
wrong_count = 0

verification_results = []

for idx, city in sample_cities.iterrows():
    city_name = city[city_col]
    lat = city[lat_col]
    lon = city[lon_col]
    
    # Skip if coordinates are invalid
    if pd.isna(lat) or pd.isna(lon):
        continue
    
    # Get expected region
    min_lat, max_lat, min_lon, max_lon, region_name = get_expected_region(city_name)
    
    # Check if coordinates are in expected region
    in_region = (min_lat <= lat <= max_lat) and (min_lon <= lon <= max_lon)
    
    if in_region:
        status = "+"
        status_text = "CORRECT"
        correct_count += 1
    else:
        # Check if just slightly outside (border cities)
        lat_diff = min(abs(lat - min_lat), abs(lat - max_lat))
        lon_diff = min(abs(lon - min_lon), abs(lon - max_lon))
        
        if lat_diff < 1.0 and lon_diff < 1.0:
            status = "~"
            status_text = "ACCEPTABLE"
            suspicious_count += 1
        else:
            status = "X"
            status_text = "WRONG"
            wrong_count += 1
    
    print(f"{status} {str(city_name):<30s} {lat:>8.4f}, {lon:>9.4f}")
    print(f"  Expected region: {region_name}")
    print(f"  Status: {status_text}")
    print()
    
    verification_results.append({
        'city': city_name,
        'lat': lat,
        'lon': lon,
        'expected_region': region_name,
        'status': status_text,
        'gyms': city.get('num_all_gyms', city.get('Total_Gyms', 0))
    })

print("="*80)
print("SUMMARY")
print("="*80)

print(f"\nTotal verified: {sample_size}")
print(f"  + Correct: {correct_count} ({correct_count/sample_size*100:.1f}%)")
print(f"  ~ Acceptable (border): {suspicious_count} ({suspicious_count/sample_size*100:.1f}%)")
print(f"  X Wrong: {wrong_count} ({wrong_count/sample_size*100:.1f}%)")

if wrong_count > 0:
    print("\nCities with potential issues:")
    for result in verification_results:
        if result['status'] == 'WRONG':
            print(f"  - {result['city']}")
            print(f"    Coords: {result['lat']:.4f}, {result['lon']:.4f}")
            print(f"    Expected: {result['expected_region']}")

overall_accuracy = (correct_count + suspicious_count) / sample_size * 100

print(f"\nOverall Accuracy: {overall_accuracy:.1f}%")

if overall_accuracy >= 95:
    print("\n+ EXCELLENT! Coordinates are highly accurate.")
elif overall_accuracy >= 80:
    print("\n~ GOOD! Most coordinates are correct, minor issues.")
else:
    print("\nX POOR! Significant coordinate errors detected.")

print("\n" + "="*80)

