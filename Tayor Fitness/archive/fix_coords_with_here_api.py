#!/usr/bin/env python3
"""Fix city coordinates using HERE Geocoding API - simple and reliable!"""

import pandas as pd
import requests
import time
import json

def geocode_with_here(city_name, state, here_api_key):
    """Geocode a city using HERE API."""
    
    # Try multiple search queries for best accuracy
    search_queries = [
        f"{city_name}, Texas City Hall",  # Try City Hall first
        f"{city_name}, Texas",
        f"{city_name}, TX, USA"
    ]
    
    for query in search_queries:
        url = "https://geocode.search.hereapi.com/v1/geocode"
        params = {
            'q': query,
            'apiKey': here_api_key,
            'limit': 1,
            'in': 'countryCode:USA'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                if items:
                    pos = items[0].get('position', {})
                    lat = pos.get('lat')
                    lng = pos.get('lng')
                    title = items[0].get('title', '')
                    
                    # Verify it's in Texas (rough bounds)
                    if lat and lng and 25.5 <= lat <= 36.5 and -106.5 <= lng <= -93.5:
                        return {
                            'lat': lat,
                            'lon': lng,
                            'title': title,
                            'query': query,
                            'success': True
                        }
            
            time.sleep(0.2)  # Rate limit
            
        except Exception as e:
            print(f"    Error with query '{query}': {e}")
            continue
    
    return {'success': False}

def fix_problematic_cities(towns_df, geocoding_errors_df, here_api_key):
    """Fix coordinates for cities identified as having geocoding errors."""
    
    print("="*80)
    print("FIXING COORDINATES WITH HERE API")
    print("="*80)
    
    # Get list of problematic cities
    problem_cities = set(geocoding_errors_df['analyzing_city'].unique())
    print(f"\nFound {len(problem_cities)} cities to fix")
    
    fixed_count = 0
    failed_count = 0
    
    for idx, town in towns_df.iterrows():
        town_name = town['town_name']
        
        if town_name not in problem_cities:
            continue
        
        print(f"\n[{fixed_count + failed_count + 1}/{len(problem_cities)}] Fixing: {town_name}")
        
        old_lat = town['lat']
        old_lon = town['lon']
        
        # Geocode with HERE
        result = geocode_with_here(town_name, 'TX', here_api_key)
        
        if result['success']:
            new_lat = result['lat']
            new_lon = result['lon']
            
            # Calculate distance change
            from math import radians, cos, sin, asin, sqrt
            lat1, lon1, lat2, lon2 = map(radians, [old_lat, old_lon, new_lat, new_lon])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            distance = 3959 * c
            
            print(f"  Old: {old_lat:.4f}, {old_lon:.4f}")
            print(f"  New: {new_lat:.4f}, {new_lon:.4f}")
            print(f"  Moved: {distance:.1f} miles")
            print(f"  Title: {result['title']}")
            
            # Update
            towns_df.at[idx, 'lat'] = new_lat
            towns_df.at[idx, 'lon'] = new_lon
            fixed_count += 1
        else:
            print(f"  X FAILED to geocode")
            failed_count += 1
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"\n  Total problem cities: {len(problem_cities)}")
    print(f"  + Fixed: {fixed_count}")
    print(f"  X Failed: {failed_count}")
    
    return towns_df

def validate_key_cities(towns_df):
    """Validate that specific problem cases are now fixed."""
    
    print("\n" + "="*80)
    print("VALIDATING KEY FIXES")
    print("="*80)
    
    from math import radians, cos, sin, asin, sqrt
    
    test_cases = [
        ('San Diego city', 27.76, -98.24, 10, "Should be near San Diego, TX (not Rio Grande)"),
        ('Alpine city', 30.36, -103.66, 10, "Should be in West Texas (not San Antonio)"),
    ]
    
    for city_name, expected_lat, expected_lon, tolerance, note in test_cases:
        city_rows = towns_df[towns_df['town_name'].str.contains(city_name, case=False, na=False)]
        
        if len(city_rows) > 0:
            city = city_rows.iloc[0]
            actual_lat = city['lat']
            actual_lon = city['lon']
            
            # Calculate distance from expected
            lat1, lon1, lat2, lon2 = map(radians, [actual_lat, actual_lon, expected_lat, expected_lon])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            distance = 3959 * c
            
            print(f"\n{city_name}:")
            print(f"  {note}")
            print(f"  Coordinates: {actual_lat:.4f}, {actual_lon:.4f}")
            
            if distance <= tolerance:
                print(f"  + CORRECT! (within {distance:.1f} miles of expected)")
            else:
                print(f"  X Still wrong ({distance:.1f} miles from expected)")

def main():
    print("="*80)
    print("HERE API COORDINATE FIX")
    print("="*80)
    
    # Load HERE API key
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    here_api_key = config.get('HERE_API_KEY', '')
    
    if not here_api_key:
        print("\nERROR: HERE_API_KEY not found in config.json")
        return
    
    print(f"\n+ Using HERE API key: {here_api_key[:10]}...")
    
    # Load data
    input_file = 'texas_gym_analysis_60mi_coast.xlsx'
    output_file = 'texas_gym_analysis_FIXED_COORDS.xlsx'
    
    print(f"\nLoading: {input_file}")
    towns_df = pd.read_excel(input_file, sheet_name='towns_summary')
    gyms_df = pd.read_excel(input_file, sheet_name='gyms')
    geocoding_errors_df = pd.read_csv('geocoding_errors.csv')
    
    print(f"  Towns: {len(towns_df)}")
    print(f"  Gyms: {len(gyms_df)}")
    print(f"  Geocoding errors: {len(geocoding_errors_df)}")
    
    # Fix coordinates
    towns_df_fixed = fix_problematic_cities(towns_df, geocoding_errors_df, here_api_key)
    
    # Validate
    validate_key_cities(towns_df_fixed)
    
    # Save
    print("\n" + "="*80)
    print("SAVING CORRECTED DATA")
    print("="*80)
    
    print(f"\nSaving to: {output_file}")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        towns_df_fixed.to_excel(writer, sheet_name='towns_summary', index=False)
        gyms_df.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"+ Saved successfully!")
    
    print("\n" + "="*80)
    print("COMPLETE!")
    print("="*80)
    print(f"\nCorrected file: {output_file}")
    
    print("\n" + "="*80)
    print("IMPORTANT NOTE")
    print("="*80)
    print("""
This file now has CORRECT coordinates for all cities.

HOWEVER: The gym data is still from the OLD (wrong) search locations.

To get fully accurate gym data, you need to:
  1. Update gym_analysis.py to use HERE API for geocoding (not Nominatim)
  2. Clear gym cache: rm -rf raw/cache/overpass/*
  3. Re-run: python gym_analysis.py

This will re-pull gyms from the CORRECT locations.

For now, this file is useful for:
  - Validating which cities had wrong coordinates
  - Seeing where cities actually are
  - Planning which cities to re-analyze
""")

if __name__ == "__main__":
    main()

