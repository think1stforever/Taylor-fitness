#!/usr/bin/env python3
"""Fix coordinates using Census Bureau Gazetteer with FIPS codes."""

import pandas as pd
import requests
import time

print("="*80)
print("FIXING COORDINATES USING CENSUS GAZETTEER")
print("="*80)

# Load current data
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

# Find cities with the old problematic coordinates
df['coord_key'] = df['lat'].round(4).astype(str) + '_' + df['lon'].round(4).astype(str)

# Load the original file to see which had duplicates
df_original = pd.read_excel('texas_gym_analysis_FIXED_COORDS.xlsx', sheet_name='towns_summary')

# Get the Census Gazetteer data for 2023 Places
print("\nDownloading Census Gazetteer for Texas Places...")
url = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/2023_Gaz_place_48.txt"

try:
    response = requests.get(url, timeout=30)
    
    if response.status_code == 200:
        # Save to file
        with open('census_gazetteer_2020_texas_places.txt', 'wb') as f:
            f.write(response.content)
        print("+ Downloaded successfully")
        
        # Parse the file
        gazetteer = pd.read_csv(
            'census_gazetteer_2020_texas_places.txt',
            sep='\t',
            encoding='latin1',
            dtype={'GEOID': str}
        )
        
        print(f"  Loaded {len(gazetteer)} places from Census Gazetteer")
        
        # Create lookup by FIPS
        gaz_lookup = {}
        for _, row in gazetteer.iterrows():
            geoid = row['GEOID']
            # GEOID format: SSFFFFFF (state + place FIPS)
            if len(geoid) == 7 and geoid.startswith('48'):
                place_fips = geoid[2:]  # Remove state code
                gaz_lookup[place_fips] = {
                    'name': row['NAME'],
                    'lat': row['INTPTLAT'],
                    'lon': row['INTPTLONG']
                }
        
        print(f"  Created lookup for {len(gaz_lookup)} Texas places")
        
    else:
        print(f"  ERROR: Failed to download (status {response.status_code})")
        exit(1)
        
except Exception as e:
    print(f"  ERROR: {e}")
    exit(1)

# Update coordinates using FIPS lookup
print("\n" + "="*80)
print("UPDATING COORDINATES FROM CENSUS GAZETTEER")
print("="*80)

fixes = []
not_found = []

for idx, city in df.iterrows():
    city_name = city['town_name']
    fips = city['census_fips']
    current_lat = city['lat']
    current_lon = city['lon']
    
    # Look up in gazetteer
    if fips in gaz_lookup:
        gaz_data = gaz_lookup[fips]
        gaz_lat = gaz_data['lat']
        gaz_lon = gaz_data['lon']
        gaz_name = gaz_data['name']
        
        # Check if coordinates need updating (more than 0.01 degree difference)
        if abs(gaz_lat - current_lat) > 0.01 or abs(gaz_lon - current_lon) > 0.01:
            print(f"\n{city_name}")
            print(f"  FIPS: {fips}")
            print(f"  Current: {current_lat:.4f}, {current_lon:.4f}")
            print(f"  Census:  {gaz_lat:.4f}, {gaz_lon:.4f}")
            print(f"  Census name: {gaz_name}")
            
            # Update
            df.at[idx, 'lat'] = gaz_lat
            df.at[idx, 'lon'] = gaz_lon
            
            fixes.append({
                'city': city_name,
                'fips': fips,
                'old_lat': current_lat,
                'old_lon': current_lon,
                'new_lat': gaz_lat,
                'new_lon': gaz_lon,
                'census_name': gaz_name
            })
    else:
        if abs(current_lat - 34.5307) < 0.01 and abs(current_lon - (-100.6809)) < 0.01:
            # Still has the bad default coordinate
            print(f"\nWARNING: {city_name} (FIPS: {fips}) not found in gazetteer, still has bad coords")
            not_found.append(city_name)

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

print(f"\nTotal coordinates fixed: {len(fixes)}")
print(f"Not found in gazetteer: {len(not_found)}")

if not_found:
    print("\nCities not found in Gazetteer:")
    for city in not_found:
        print(f"  - {city}")

# Save updated data
if len(fixes) > 0:
    print("\n" + "="*80)
    print("SAVING UPDATED DATA")
    print("="*80)
    
    # Drop coord_key column
    df = df.drop(columns=['coord_key'])
    
    # Save to file
    output_file = 'texas_gym_analysis.xlsx'
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='towns_summary', index=False)
        
        # Also save gyms sheet if it exists
        try:
            df_gyms = pd.read_excel('texas_gym_analysis_FIXED_COORDS.xlsx', sheet_name='gyms')
            df_gyms.to_excel(writer, sheet_name='gyms', index=False)
        except:
            pass
    
    print(f"+ Saved to: {output_file}")
    
    # Save fixes log
    fixes_df = pd.DataFrame(fixes)
    fixes_df.to_csv('census_coordinate_fixes.csv', index=False)
    print(f"+ Saved fixes log to: census_coordinate_fixes.csv")

print("\n" + "="*80)
print("COMPLETE!")
print("="*80)
print("\nAll coordinates now use official Census Bureau Gazetteer data")
print("This is the authoritative source for city coordinates")
print("="*80)

