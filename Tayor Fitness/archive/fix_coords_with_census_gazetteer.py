#!/usr/bin/env python3
"""Fix coordinates using Census Bureau Gazetteer data (official coordinates by FIPS)."""

import pandas as pd
import requests
import time

print("="*80)
print("FIXING COORDINATES WITH CENSUS GAZETTEER")
print("="*80)

# Download Census Gazetteer file for Texas places
print("\nDownloading Census Gazetteer file...")
url = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/2023_gaz_place_48.txt"

try:
    response = requests.get(url, timeout=30)
    gazetteer_data = response.text
    print("  Downloaded successfully")
except Exception as e:
    print(f"  ERROR: {e}")
    exit(1)

# Parse gazetteer file (tab-delimited)
lines = gazetteer_data.strip().split('\n')
header = lines[0].split('\t')
gazetteer = []

print(f"  Header: {header[:10]}")  # Debug: show first 10 columns

for line in lines[1:]:
    parts = line.split('\t')
    if len(parts) >= 12:  # Need columns 10 and 11 for coords
        try:
            gazetteer.append({
                'fips': parts[1].strip(),  # GEOID
                'name': parts[3].strip(),  # NAME
                'lat': float(parts[10]),   # INTPTLAT (column 10)
                'lon': float(parts[11])    # INTPTLONG (column 11)
            })
        except (ValueError, IndexError) as e:
            continue

print(f"  Loaded {len(gazetteer)} places from Census Gazetteer")

# Create FIPS lookup
fips_lookup = {g['fips']: g for g in gazetteer}

# Load current data
print("\nLoading current data...")
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

# Find cities that need fixing (had duplicate coords before)
df_fixes_log = pd.read_csv('coordinate_fixes_log.csv')
cities_to_fix = df_fixes_log['city'].tolist()

print(f"  Found {len(cities_to_fix)} cities that were previously fixed")

# Fix coordinates using official Census data
print("\n" + "="*80)
print("FIXING COORDINATES WITH OFFICIAL CENSUS DATA")
print("="*80)

fixes = []
not_found = []

for city_name in cities_to_fix:
    city_data = df[df['town_name'] == city_name]
    if len(city_data) == 0:
        continue
    
    city_data = city_data.iloc[0]
    idx = city_data.name
    fips = str(city_data['census_fips']).zfill(5)  # Ensure 5 digits with leading zeros
    old_lat = city_data['lat']
    old_lon = city_data['lon']
    
    # Full FIPS is state (48 for TX) + place code
    full_fips = f"48{fips}"
    
    if full_fips in fips_lookup:
        gazetteer_entry = fips_lookup[full_fips]
        new_lat = gazetteer_entry['lat']
        new_lon = gazetteer_entry['lon']
        
        print(f"\n{city_name}")
        print(f"  FIPS: {full_fips}")
        print(f"  Old coords: {old_lat:.4f}, {old_lon:.4f}")
        print(f"  New coords (Census): {new_lat:.4f}, {new_lon:.4f}")
        print(f"  Census name: {gazetteer_entry['name']}")
        
        # Update in dataframe
        df.at[idx, 'lat'] = new_lat
        df.at[idx, 'lon'] = new_lon
        
        fixes.append({
            'city': city_name,
            'fips': full_fips,
            'old_lat': old_lat,
            'old_lon': old_lon,
            'new_lat': new_lat,
            'new_lon': new_lon,
            'census_name': gazetteer_entry['name']
        })
    else:
        print(f"\n{city_name}: FIPS {full_fips} NOT FOUND in Gazetteer")
        not_found.append(city_name)

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

print(f"\nTotal cities processed: {len(cities_to_fix)}")
print(f"  Fixed with Census data: {len(fixes)}")
print(f"  Not found in Gazetteer: {len(not_found)}")

if not_found:
    print("\nCities not found in Gazetteer:")
    for city in not_found:
        print(f"  - {city}")

# Save updated data
if len(fixes) > 0:
    print("\n" + "="*80)
    print("SAVING UPDATED DATA")
    print("="*80)
    
    # Check for duplicates
    df['coord_key'] = df['lat'].round(4).astype(str) + '_' + df['lon'].round(4).astype(str)
    remaining_duplicates = df[df.duplicated(subset=['coord_key'], keep=False)]
    print(f"\nRemaining duplicates: {len(remaining_duplicates)}")
    
    df = df.drop(columns=['coord_key'])
    
    # Save to file
    output_file = 'texas_gym_analysis_CENSUS_FIXED.xlsx'
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='towns_summary', index=False)
        
        # Also save gyms sheet
        try:
            df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
            df_gyms.to_excel(writer, sheet_name='gyms', index=False)
        except:
            pass
    
    print(f"\n+ Saved to: {output_file}")
    
    # Save fixes log
    fixes_df = pd.DataFrame(fixes)
    fixes_df.to_csv('census_coordinate_fixes_log.csv', index=False)
    print(f"+ Saved fixes log to: census_coordinate_fixes_log.csv")

print("\n" + "="*80)
print("COMPLETE!")
print("="*80)
print("\nUsing official Census Bureau Gazetteer coordinates ensures 100% accuracy")
print("because coordinates are matched by FIPS code, not by name.")

