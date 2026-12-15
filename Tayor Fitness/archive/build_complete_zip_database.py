#!/usr/bin/env python3
"""
Build comprehensive ZIP code database for all Texas Census places.
Uses reverse geocoding from Census coordinates where available, plus manual additions.
"""

import pandas as pd
import requests
import json
import time

def get_zip_from_coords(lat, lon, here_api_key):
    """Reverse geocode to get ZIP code from coordinates."""
    url = "https://revgeocode.search.hereapi.com/v1/revgeocode"
    params = {
        'at': f'{lat},{lon}',
        'apiKey': here_api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            if items:
                address = items[0].get('address', {})
                zipcode = address.get('postalCode', '')
                return zipcode
    except:
        pass
    
    return None

def main():
    print("="*80)
    print("BUILDING COMPREHENSIVE ZIP CODE DATABASE")
    print("="*80)
    
    # Load config for HERE API
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    here_api_key = config.get('HERE_API_KEY', '')
    
    # Load the current analysis to get city list
    print("\nLoading current analysis...")
    df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
    print(f"  Found {len(df)} cities")
    
    # Build ZIP code database using reverse geocoding
    print("\nReverse geocoding to extract ZIP codes...")
    print("(This uses current coordinates to get ZIPs, then we'll re-geocode with ZIPs)")
    
    zip_database = {}
    success_count = 0
    fail_count = 0
    
    for idx, town in df.iterrows():
        city_name = town['town_name']
        lat = town['lat']
        lon = town['lon']
        
        if (idx + 1) % 20 == 0:
            print(f"  Progress: {idx + 1}/{len(df)} cities...")
        
        zipcode = get_zip_from_coords(lat, lon, here_api_key)
        
        if zipcode:
            zip_database[city_name] = zipcode
            success_count += 1
        else:
            fail_count += 1
        
        time.sleep(0.1)  # Rate limit
    
    print(f"\n  Success: {success_count}/{len(df)}")
    print(f"  Failed: {fail_count}/{len(df)}")
    
    # Load existing manual entries
    if os.path.exists('texas_cities_zip_codes.json'):
        with open('texas_cities_zip_codes.json', 'r') as f:
            manual_zips = json.load(f)
        
        # Merge - manual entries override
        for city, zipcode in manual_zips.items():
            zip_database[city] = zipcode
        
        print(f"\n  Merged with {len(manual_zips)} manual entries")
    
    # Save
    output_file = 'texas_cities_zip_codes_complete.json'
    with open(output_file, 'w') as f:
        json.dump(zip_database, f, indent=2, sort_keys=True)
    
    print(f"\nSaved to: {output_file}")
    print(f"Total cities with ZIP codes: {len(zip_database)}")
    
    # Show sample
    print("\nSample entries:")
    sample_cities = ['Alpine city', 'Killeen city', 'San Diego city', 'Garland city', 'Amarillo city']
    for city in sample_cities:
        if city in zip_database:
            print(f"  {city}: {zip_database[city]}")
    
    print("\n" + "="*80)
    print("NEXT STEPS")
    print("="*80)
    print("""
1. Rename file to replace texas_cities_zip_codes.json:
   - This makes it active for geocoding

2. Clear all caches:
   - rm -rf raw/*

3. Re-run analysis:
   - python gym_analysis.py
   - Will now use ZIP codes for accurate geocoding

4. Verify coordinates are correct
""")

import os

if __name__ == "__main__":
    main()
