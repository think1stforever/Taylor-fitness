#!/usr/bin/env python3
"""
Fix coordinates using Census API geography endpoints.
This uses the official Census coordinates from their Geographic API.
"""

import pandas as pd
import requests
import time
from typing import Dict, Tuple

def get_place_coordinates_from_census(place_fips: str) -> Tuple[float, float, str]:
    """
    Get official coordinates for a place from Census API.
    Uses the ACS API which includes geographic coordinates.
    """
    
    # Try multiple Census APIs that include coordinates
    
    # Method 1: Try ACS 5-Year (includes coordinates in some cases)
    try:
        url = "https://api.census.gov/data/2020/acs/acs5"
        params = {
            'get': 'NAME',
            'for': f'place:{place_fips}',
            'in': 'state:48'
        }
        
        response = requests.get(url, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if len(data) > 1:
                name = data[1][0]
                # This gives us the name but not coordinates
                # We need to use a different approach
                pass
    except:
        pass
    
    # Method 2: Use Tiger Web Mapping Service
    # This is the most reliable way to get official Census coordinates
    try:
        # TIGERweb REST API - Places layer
        base_url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/8/query"
        
        params = {
            'where': f"STATE='48' AND PLACEFP='{place_fips}'",
            'outFields': 'NAME,INTPTLAT,INTPTLON',
            'returnGeometry': 'false',
            'f': 'json'
        }
        
        response = requests.get(base_url, params=params, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'features' in data and len(data['features']) > 0:
                feature = data['features'][0]
                attributes = feature['attributes']
                
                name = attributes.get('NAME', '')
                lat = attributes.get('INTPTLAT')
                lon = attributes.get('INTPTLON')
                
                if lat and lon:
                    return float(lat), float(lon), name
        
        time.sleep(0.2)  # Rate limiting
        
    except Exception as e:
        pass
    
    return None, None, None

def fix_coordinates_batch(towns_df: pd.DataFrame) -> pd.DataFrame:
    """Fix coordinates for all towns using Census TIGERweb API."""
    
    print("="*80)
    print("FIXING COORDINATES USING CENSUS TIGERWEB API")
    print("="*80)
    
    fixed_count = 0
    no_change_count = 0
    failed_count = 0
    
    total = len(towns_df)
    
    for idx, town in towns_df.iterrows():
        town_name = town['town_name']
        census_fips = str(town.get('census_fips', ''))
        
        if not census_fips or census_fips == 'nan':
            print(f"[{idx+1}/{total}] {town_name}: No FIPS - skipping")
            failed_count += 1
            continue
        
        # Extract place FIPS (last 5 digits)
        if len(census_fips) >= 5:
            place_fips = census_fips if len(census_fips) == 5 else census_fips[-5:]
        else:
            place_fips = census_fips.zfill(5)
        
        # Get coordinates from Census
        new_lat, new_lon, census_name = get_place_coordinates_from_census(place_fips)
        
        if new_lat and new_lon:
            old_lat = town['lat']
            old_lon = town['lon']
            
            # Calculate distance change
            from math import radians, cos, sin, asin, sqrt
            def haversine(lat1, lon1, lat2, lon2):
                lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
                dlat = lat2 - lat1
                dlon = lon2 - lon1
                a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                c = 2 * asin(sqrt(a))
                return 3959 * c
            
            distance_change = haversine(old_lat, old_lon, new_lat, new_lon)
            
            if distance_change > 1.0:
                print(f"[{idx+1}/{total}] {town_name}: FIXED ({distance_change:.1f} mi change)")
                print(f"   Old: {old_lat:.4f}, {old_lon:.4f}")
                print(f"   New: {new_lat:.4f}, {new_lon:.4f}")
                
                towns_df.at[idx, 'lat'] = new_lat
                towns_df.at[idx, 'lon'] = new_lon
                fixed_count += 1
            else:
                print(f"[{idx+1}/{total}] {town_name}: OK (no change needed)")
                no_change_count += 1
        else:
            print(f"[{idx+1}/{total}] {town_name}: FAILED to get coordinates")
            failed_count += 1
        
        # Progress update
        if (idx + 1) % 10 == 0:
            print(f"\nProgress: {idx+1}/{total} ({(idx+1)/total*100:.1f}%)")
            print(f"  Fixed: {fixed_count}, OK: {no_change_count}, Failed: {failed_count}\n")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total cities: {total}")
    print(f"  Fixed: {fixed_count}")
    print(f"  Already correct: {no_change_count}")
    print(f"  Failed: {failed_count}")
    
    return towns_df

def main():
    print("="*80)
    print("CENSUS TIGERWEB API COORDINATE FIX")
    print("="*80)
    print("\nThis uses the official Census TIGERweb REST API")
    print("to get authoritative coordinates for each place.")
    print("\nThis will take 5-10 minutes for 385 cities...")
    
    # Load current data
    print("\n" + "="*80)
    print("LOADING CURRENT DATA")
    print("="*80)
    
    towns_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')
    print(f"\nLoaded {len(towns_df)} towns")
    
    # Fix coordinates
    towns_df_fixed = fix_coordinates_batch(towns_df.copy())
    
    # Save
    print("\n" + "="*80)
    print("SAVING CORRECTED DATA")
    print("="*80)
    
    towns_df_fixed.to_csv('towns_with_corrected_coordinates.csv', index=False)
    print(f"\nSaved to: towns_with_corrected_coordinates.csv")
    
    # Validation
    print("\n" + "="*80)
    print("VALIDATION - CHECKING PROBLEM CITIES")
    print("="*80)
    
    problem_cities = [
        ('San Diego city', 'Should be ~27.76, -98.24 (NOT Rio Grande City)'),
        ('Alpine city', 'Should be in West Texas (~30.36, -103.66)'),
        ('Alamo city', 'Should NOT be in San Antonio'),
        ('Willow Park city', 'Should NOT be in El Paso')
    ]
    
    for city_name, expected in problem_cities:
        town_row = towns_df_fixed[towns_df_fixed['town_name'] == city_name]
        if len(town_row) > 0:
            town = town_row.iloc[0]
            print(f"\n{city_name}:")
            print(f"  Coordinates: {town['lat']:.4f}, {town['lon']:.4f}")
            print(f"  Expected: {expected}")
    
    print("\n" + "="*80)
    print("NEXT STEP")
    print("="*80)
    print("""
Coordinates have been corrected!

Now you need to RE-RUN the gym analysis with these coordinates:

1. Update gym_analysis.py to use corrected coordinates
2. Clear gym cache: rm -rf raw/cache/overpass/*
3. Re-run: python gym_analysis.py
4. Verify San Diego finds San Diego gyms (not Rio Grande)

This will regenerate all gym assignments with correct locations.
""")

if __name__ == "__main__":
    main()

