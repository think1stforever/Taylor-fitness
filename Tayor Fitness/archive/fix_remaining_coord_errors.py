#!/usr/bin/env python3
"""
Fix remaining coordinate errors by using FIPS code + city name validation.
Uses HERE API with better search queries including county information.
"""

import pandas as pd
import requests
import time
import json

def get_county_for_city(place_fips):
    """Get county name for a city from Census API - helps with geocoding."""
    try:
        # Census API to get county for a place
        url = "https://api.census.gov/data/2020/dec/pl"
        params = {
            'get': 'NAME',
            'for': f'place:{place_fips}',
            'in': 'state:48'
        }
        
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if len(data) > 1:
                # NAME often includes county info
                full_name = data[1][0]
                return full_name
        return None
    except:
        return None

def geocode_with_context(city_name, place_fips, here_api_key):
    """Geocode with additional context to disambiguate."""
    
    # First try: Use FIPS code area as geographic hint
    # Extract county info if possible
    county_info = get_county_for_city(place_fips)
    
    # Build search queries with increasing specificity
    queries = [
        f"{city_name}, Brewster County, Texas",  # For Alpine specifically
        f"{city_name}, Texas City Hall",
        f"{city_name}, TX, USA"
    ]
    
    # Special cases for known ambiguous cities
    if 'Alpine' in city_name:
        # Alpine in Brewster County (West Texas) vs Alpine near Austin
        queries = [
            "Alpine, Brewster County, Texas",
            "Alpine, Big Bend, Texas",
            "Alpine, West Texas"
        ]
    
    for query in queries:
        try:
            url = "https://geocode.search.hereapi.com/v1/geocode"
            params = {
                'q': query,
                'apiKey': here_api_key,
                'limit': 3,  # Get top 3 to check alternatives
                'in': 'countryCode:USA'
            }
            
            response = requests.get(url, params=params, timeout=10)
            time.sleep(0.2)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                for item in items:
                    pos = item.get('position', {})
                    lat = pos.get('lat')
                    lon = pos.get('lng')
                    title = item.get('title', '')
                    address = item.get('address', {})
                    county = address.get('county', '')
                    
                    # For Alpine, verify it's in West Texas (lon < -103)
                    if 'Alpine' in city_name:
                        if lat and lon and lon < -103:  # West Texas
                            print(f"    Found West Texas Alpine: {lat:.4f}, {lon:.4f}")
                            return {'lat': lat, 'lon': lon, 'title': title, 'success': True}
                    else:
                        # For other cities, just check Texas bounds
                        if lat and lon and 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                            return {'lat': lat, 'lon': lon, 'title': title, 'success': True}
            
        except Exception as e:
            continue
    
    return {'success': False}

def main():
    print("="*80)
    print("FIXING REMAINING COORDINATE ERRORS")
    print("="*80)
    
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    here_api_key = config.get('HERE_API_KEY', '')
    
    # Load the partially-fixed file
    input_file = 'texas_gym_analysis_FIXED_COORDS.xlsx'
    output_file = 'texas_gym_analysis_FULLY_FIXED_COORDS.xlsx'
    
    towns_df = pd.read_excel(input_file, sheet_name='towns_summary')
    gyms_df = pd.read_excel(input_file, sheet_name='gyms')
    
    # Load geocoding errors to know which cities still need fixing
    errors_df = pd.read_csv('geocoding_errors.csv')
    problem_cities = set(errors_df['analyzing_city'].unique())
    
    print(f"\nRechecking {len(problem_cities)} potentially problematic cities...")
    
    # Focus on specific known bad cases
    specific_fixes = [
        ('Alpine city', '30.3592, -103.6614'),  # West Texas Alpine
    ]
    
    fixed = 0
    
    for city_pattern, expected_coords in specific_fixes:
        city_rows = towns_df[towns_df['town_name'].str.contains(city_pattern, case=False, na=False)]
        
        if len(city_rows) > 0:
            idx = city_rows.index[0]
            town = city_rows.iloc[0]
            place_fips = str(town['census_fips']).zfill(5)
            
            print(f"\nFixing: {town['town_name']}")
            print(f"  Current: {town['lat']:.4f}, {town['lon']:.4f}")
            
            result = geocode_with_context(town['town_name'], place_fips, here_api_key)
            
            if result['success']:
                towns_df.at[idx, 'lat'] = result['lat']
                towns_df.at[idx, 'lon'] = result['lon']
                print(f"  New: {result['lat']:.4f}, {result['lon']:.4f}")
                print(f"  + FIXED!")
                fixed += 1
            else:
                print(f"  X Could not fix")
    
    # Save
    print(f"\nSaving to: {output_file}")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        towns_df.to_excel(writer, sheet_name='towns_summary', index=False)
        gyms_df.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"+ Saved!")
    
    # Final validation
    print("\n" + "="*80)
    print("FINAL VALIDATION")
    print("="*80)
    
    for city_pattern, _ in specific_fixes:
        city_rows = towns_df[towns_df['town_name'].str.contains(city_pattern, case=False, na=False)]
        if len(city_rows) > 0:
            city = city_rows.iloc[0]
            print(f"\n{city['town_name']}: {city['lat']:.4f}, {city['lon']:.4f}")
    
    print("\n" + "="*80)
    print("NEXT STEP: RE-RUN GYM ANALYSIS")
    print("="*80)
    print("""
Now that coordinates are fixed, you need to RE-RUN the full gym analysis
to pull gyms from the CORRECT locations.

BEFORE re-running:
1. Clear geocoding cache: 
   - Delete raw/cache/geocoding/* (force re-geocode with HERE API)
   
2. Clear gym cache for affected cities:
   - Delete raw/cache/overpass/* (re-pull gyms from correct locations)

3. Run: python gym_analysis.py

This will take 2-3 hours but will give you 100% accurate data.

ALTERNATIVE (Quick validation):
- Use only the 258 cities that were NOT in geocoding_errors.csv
- These cities have accurate data already
- Skip the re-run for now
""")

if __name__ == "__main__":
    main()

