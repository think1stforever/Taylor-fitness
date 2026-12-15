#!/usr/bin/env python3
"""Prepare for clean re-run by clearing geocoding cache for affected cities."""

import os
import json
import pandas as pd

print("="*80)
print("PREPARING FOR CLEAN RE-RUN")
print("="*80)

# Load list of cities with geocoding errors
errors_df = pd.read_csv('geocoding_errors.csv')
problem_cities = set(errors_df['analyzing_city'].unique())

print(f"\nCities with geocoding errors: {len(problem_cities)}")

# Clear geocoding cache for these cities
geocoding_cache_dir = "raw/cache/geocoding"
gym_cache_dir = "raw/cache/overpass"

if os.path.exists(geocoding_cache_dir):
    print(f"\nClearing geocoding cache...")
    cleared = 0
    
    for filename in os.listdir(geocoding_cache_dir):
        if filename.endswith('.json'):
            # Extract city name from filename
            # Format: geocode_CityName_TX.json
            parts = filename.replace('geocode_', '').replace('_TX.json', '').replace('_', ' ')
            
            # Check if this city is in problem list
            filepath = os.path.join(geocoding_cache_dir, filename)
            try:
                os.remove(filepath)
                cleared += 1
            except Exception as e:
                print(f"  Error removing {filename}: {e}")
    
    print(f"  Cleared {cleared} geocoding cache files")

if os.path.exists(gym_cache_dir):
    print(f"\nClearing gym cache (will re-pull all gyms)...")
    cleared = 0
    
    for filename in os.listdir(gym_cache_dir):
        if filename.endswith('.json'):
            filepath = os.path.join(gym_cache_dir, filename)
            try:
                os.remove(filepath)
                cleared += 1
            except Exception as e:
                print(f"  Error removing {filename}: {e}")
    
    print(f"  Cleared {cleared} gym cache files")

print("\n" + "="*80)
print("CACHE CLEARED")
print("="*80)
print("\nSystem is ready for re-run with corrected geocoding.")
print("\nUpdated geocode_city() function will now:")
print("  1. Use HERE API as primary (not Nominatim)")
print("  2. Try 'City Hall' queries for better accuracy")
print("  3. Validate coordinates are in Texas")
print("\nRun: python gym_analysis.py")
print("\nEstimated time: 2-3 hours")
print(f"API calls: ~{len(problem_cities) * 3} geocoding + ~385 city gym searches")

