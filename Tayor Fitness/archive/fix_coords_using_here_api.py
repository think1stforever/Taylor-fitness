#!/usr/bin/env python3
"""
Fix city coordinates using HERE API Geocoding.
This will re-geocode all cities, especially the 127 with known issues.
"""

import pandas as pd
import requests
import json
import time
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in miles."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

def geocode_with_here(city_name, here_api_key):
    """Geocode city using HERE API with specific queries for better accuracy."""
    
    # Try multiple search strategies for city hall/government center
    search_queries = [
        f"{city_name} city hall, Texas",
        f"{city_name} city, Texas",
        f"{city_name}, TX",
        f"{city_name} town, Texas"
    ]
    
    url = "https://geocode.search.hereapi.com/v1/geocode"
    
    for query in search_queries:
        try:
            params = {
                'q': query,
                'apiKey': here_api_key,
                'limit': 5,  # Get multiple results to find best match
                'in': 'countryCode:USA'  # Limit to USA
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                if items:
                    # Look for the best match
                    for item in items:
                        pos = item.get('position', {})
                        lat = pos.get('lat')
                        lon = pos.get('lng')
                        address = item.get('address', {})
                        
                        # Verify it's in Texas
                        if lat and lon and 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                            # Check if address contains Texas/TX
                            state = address.get('state', '')
                            if 'TX' in state.upper() or 'TEXAS' in state.upper():
                                # Check if the city name matches reasonably
                                addr_city = address.get('city', '').upper()
                                city_clean = city_name.upper().replace(' CITY', '').replace(' TOWN', '').replace(' CDP', '')
                                
                                if city_clean in addr_city or addr_city in city_clean:
                                    return lat, lon, query
                    
                    # If no perfect match but we have Texas results, use first one
                    for item in items:
                        pos = item.get('position', {})
                        lat = pos.get('lat')
                        lon = pos.get('lng')
                        address = item.get('address', {})
                        state = address.get('state', '')
                        
                        if lat and lon and 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                            if 'TX' in state.upper() or 'TEXAS' in state.upper():
                                return lat, lon, query
                
            time.sleep(0.2)  # Small delay between queries
            
        except Exception as e:
            continue
    
    return None, None, None

def main():
    print("="*80)
    print("FIXING COORDINATES USING HERE API")
    print("="*80)
    
    # Load API key
    import json as json_module
    with open('config.json', 'r') as f:
        config = json_module.load(f)
    
    here_key = config.get('HERE_API_KEY', '')
    if not here_key:
        print("\nERROR: HERE_API_KEY not found in config.json")
        return
    
    print(f"\nHERE API Key found: {here_key[:10]}...")
    
    # Load current data
    print("\nLoading data...")
    towns_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')
    gyms_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')
    
    print(f"  Loaded {len(towns_df)} towns, {len(gyms_df)} gyms")
    
    # Load list of problem cities
    print("\nLoading geocoding errors list...")
    try:
        errors_df = pd.read_csv('geocoding_errors.csv')
        problem_cities = set(errors_df['analyzing_city'].unique())
        print(f"  Found {len(problem_cities)} cities with known geocoding issues")
    except:
        print("  No geocoding_errors.csv found - will re-geocode all cities")
        problem_cities = set(towns_df['town_name'].unique())
    
    # Fix coordinates
    print("\n" + "="*80)
    print("RE-GEOCODING CITIES")
    print("="*80)
    
    fixed = 0
    changed = 0
    failed = 0
    api_calls = 0
    
    for idx, town in towns_df.iterrows():
        city_name = town['town_name']
        old_lat = town['lat']
        old_lon = town['lon']
        
        # Only fix problem cities (or all if no error list)
        if problem_cities and city_name not in problem_cities:
            continue
        
        print(f"\n[{idx+1}/{len(towns_df)}] {city_name}")
        print(f"  Current: {old_lat:.4f}, {old_lon:.4f}")
        
        # Geocode with HERE
        new_lat, new_lon, query_used = geocode_with_here(city_name, here_key)
        api_calls += 1
        
        if new_lat and new_lon:
            # Calculate distance change
            distance = haversine_distance(old_lat, old_lon, new_lat, new_lon)
            
            print(f"  HERE API: {new_lat:.4f}, {new_lon:.4f}")
            print(f"  Query used: {query_used}")
            print(f"  Distance change: {distance:.1f} miles")
            
            # Update coordinates
            towns_df.at[idx, 'lat'] = new_lat
            towns_df.at[idx, 'lon'] = new_lon
            
            if distance > 5:
                changed += 1
                print(f"  + SIGNIFICANT CHANGE (>5 miles)")
            else:
                print(f"  ~ Similar location")
            
            fixed += 1
        else:
            failed += 1
            print(f"  X Failed to geocode")
        
        # Rate limiting
        time.sleep(0.3)
        
        if api_calls % 50 == 0:
            print(f"\n  Progress: {api_calls} API calls made, {fixed} fixed, {failed} failed")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"\n  Total cities processed: {fixed + failed}")
    print(f"  + Fixed: {fixed}")
    print(f"  ~ Changed >5mi: {changed}")
    print(f"  X Failed: {failed}")
    print(f"  Total API calls: {api_calls}")
    
    # Validate key fixes
    print("\n" + "="*80)
    print("VALIDATING KEY FIXES")
    print("="*80)
    
    test_cases = [
        ('San Diego city', 27.76, -98.24, 10),
        ('Alpine city', 30.36, -103.66, 10)
    ]
    
    for city_name, expected_lat, expected_lon, tolerance in test_cases:
        city_rows = towns_df[towns_df['town_name'].str.contains(city_name, case=False, na=False)]
        if len(city_rows) > 0:
            city = city_rows.iloc[0]
            actual_lat = city['lat']
            actual_lon = city['lon']
            distance = haversine_distance(actual_lat, actual_lon, expected_lat, expected_lon)
            
            if distance <= tolerance:
                print(f"\n  + {city_name}: CORRECT ({distance:.1f} miles from expected)")
            else:
                print(f"\n  X {city_name}: Still off ({distance:.1f} miles from expected)")
    
    # Save corrected file
    output_file = 'texas_gym_analysis_CORRECTED_COORDS.xlsx'
    print(f"\n" + "="*80)
    print(f"SAVING CORRECTED FILE")
    print("="*80)
    print(f"\nSaving to: {output_file}")
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        towns_df.to_excel(writer, sheet_name='towns_summary', index=False)
        gyms_df.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"+ Saved successfully!")
    
    print("\n" + "="*80)
    print("COMPLETE!")
    print("="*80)
    print(f"\nCorrected file: {output_file}")
    print("\nNOTE: This fixes COORDINATES, but gym data still came from old locations.")
    print("For fully accurate data, you may need to re-run gym searches, BUT")
    print("at least now you know which cities have correct coordinates!")

if __name__ == "__main__":
    main()

