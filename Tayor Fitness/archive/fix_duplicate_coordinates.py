#!/usr/bin/env python3
"""Fix duplicate coordinates by re-geocoding affected cities."""

import pandas as pd
import requests
import time
import json

print("="*80)
print("FIXING DUPLICATE COORDINATES")
print("="*80)

# Load config for HERE API key
with open('config.json', 'r') as f:
    config = json.load(f)
    here_key = config.get('HERE_API_KEY', '')

if not here_key:
    print("ERROR: No HERE API key found in config.json")
    exit(1)

# Load ZIP code lookup
zip_lookup = {}
try:
    with open('texas_cities_zip_codes.json', 'r') as f:
        zip_lookup = json.load(f)
    print(f"Loaded ZIP codes for {len(zip_lookup)} cities")
except:
    print("Warning: Could not load ZIP code lookup")

def geocode_city_here(city_name, zip_code=None):
    """Geocode using HERE API with optional ZIP code."""
    queries = []
    
    if zip_code:
        queries.append(f"{zip_code}, TX")
        queries.append(f"{city_name}, {zip_code}, TX")
    
    queries.extend([
        f"{city_name}, Texas City Hall",
        f"{city_name}, Texas, USA",
        f"{city_name}, TX"
    ])
    
    for query in queries:
        try:
            url = "https://geocode.search.hereapi.com/v1/geocode"
            params = {
                'q': query,
                'apiKey': here_key,
                'limit': 1,
                'in': 'countryCode:USA'
            }
            
            response = requests.get(url, params=params, timeout=15)
            time.sleep(0.3)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                if items:
                    pos = items[0].get('position', {})
                    lat = pos.get('lat')
                    lon = pos.get('lng')
                    title = items[0].get('title', '')
                    
                    # Verify it's in Texas bounds
                    if lat and lon and 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                        return lat, lon, title, query
        except Exception as e:
            continue
    
    return None, None, None, None

# Load base analysis
print("\nLoading texas_gym_analysis.xlsx...")
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

# Find all cities with duplicate coordinates
df['coord_key'] = df['lat'].round(4).astype(str) + '_' + df['lon'].round(4).astype(str)
duplicates = df[df.duplicated(subset=['coord_key'], keep=False)].sort_values('coord_key')

print(f"\nFound {len(duplicates)} cities with duplicate coordinates")
print(f"  {len(duplicates['coord_key'].unique())} unique coordinate pairs")

# Re-geocode each affected city
print("\n" + "="*80)
print("RE-GEOCODING AFFECTED CITIES")
print("="*80)

fixes = []
failed = []

for idx, city in duplicates.iterrows():
    city_name = city['town_name']
    old_lat = city['lat']
    old_lon = city['lon']
    
    # Get ZIP code if available
    zip_code = zip_lookup.get(city_name)
    
    print(f"\nRe-geocoding: {city_name}")
    print(f"  Old coords: {old_lat:.4f}, {old_lon:.4f}")
    if zip_code:
        print(f"  ZIP code: {zip_code}")
    
    lat, lon, title, query = geocode_city_here(city_name, zip_code)
    
    if lat and lon:
        print(f"  New coords: {lat:.4f}, {lon:.4f}")
        print(f"  Title: {title}")
        print(f"  Query used: {query}")
        
        # Update in dataframe
        df.at[idx, 'lat'] = lat
        df.at[idx, 'lon'] = lon
        
        fixes.append({
            'city': city_name,
            'old_lat': old_lat,
            'old_lon': old_lon,
            'new_lat': lat,
            'new_lon': lon,
            'title': title,
            'query': query
        })
    else:
        print(f"  ** FAILED to geocode")
        failed.append(city_name)

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

print(f"\nTotal cities processed: {len(duplicates)}")
print(f"  Successfully fixed: {len(fixes)}")
print(f"  Failed: {len(failed)}")

if failed:
    print("\nFailed cities:")
    for city in failed:
        print(f"  - {city}")

# Save updated data
if len(fixes) > 0:
    print("\n" + "="*80)
    print("SAVING UPDATED DATA")
    print("="*80)
    
    # Recalculate coord_key
    df['coord_key'] = df['lat'].round(4).astype(str) + '_' + df['lon'].round(4).astype(str)
    
    # Check if duplicates still exist
    remaining_duplicates = df[df.duplicated(subset=['coord_key'], keep=False)]
    print(f"\nRemaining duplicates: {len(remaining_duplicates)}")
    
    # Drop the temporary coord_key column
    df = df.drop(columns=['coord_key'])
    
    # Save to new file
    output_file = 'texas_gym_analysis_FIXED_COORDS.xlsx'
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='towns_summary', index=False)
        
        # Also save gyms sheet if it exists
        try:
            df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
            df_gyms.to_excel(writer, sheet_name='gyms', index=False)
        except:
            pass
    
    print(f"\n+ Saved to: {output_file}")
    
    # Save fixes log
    fixes_df = pd.DataFrame(fixes)
    fixes_df.to_csv('coordinate_fixes_log.csv', index=False)
    print(f"+ Saved fixes log to: coordinate_fixes_log.csv")

print("\n" + "="*80)
print("COMPLETE!")
print("="*80)

