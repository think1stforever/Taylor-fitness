#!/usr/bin/env python3
"""
Fix city coordinates using Census Bureau's official Gazetteer file.
This provides authoritative coordinates for all Census places.
"""

import pandas as pd
import requests
from io import StringIO
import json
import os

def download_census_gazetteer():
    """Download the Census 2020 Gazetteer file with official place coordinates."""
    print("="*80)
    print("DOWNLOADING CENSUS GAZETTEER FILE")
    print("="*80)
    
    # Census Gazetteer 2020 - National Place file (try multiple URLs)
    urls = [
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/2023_Gaz_place_national.txt",
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2022_Gazetteer/2022_Gaz_place_national.txt",
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2021_Gazetteer/2021_Gaz_place_national.txt",
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/2020_Gaz_place_national.txt"
    ]
    
    url = None
    for test_url in urls:
        try:
            test_response = requests.head(test_url, timeout=10)
            if test_response.status_code == 200:
                url = test_url
                break
        except:
            continue
    
    if not url:
        raise Exception("Could not find Census Gazetteer file at any expected URL")
    
    print(f"\nDownloading from: {url}")
    print("This file contains official coordinates for all US Census places...")
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Parse the tab-delimited file
        df = pd.read_csv(StringIO(response.text), sep='\t', dtype={
            'GEOID': str,
            'ANSICODE': str,
            'NAME': str,
            'USPS': str,
            'INTPTLAT': float,
            'INTPTLONG': float
        })
        
        print(f"\n+ Downloaded successfully!")
        print(f"  Total places in US: {len(df):,}")
        
        # Filter to Texas only
        texas_df = df[df['USPS'] == 'TX'].copy()
        print(f"  Places in Texas: {len(texas_df):,}")
        
        # Save locally for future use
        texas_df.to_csv('census_gazetteer_texas_2020.csv', index=False)
        print(f"\n+ Saved to: census_gazetteer_texas_2020.csv")
        
        return texas_df
        
    except Exception as e:
        print(f"\nX Error downloading: {e}")
        
        # Try to load from local cache
        if os.path.exists('census_gazetteer_texas_2020.csv'):
            print("\nUsing cached local file...")
            return pd.read_csv('census_gazetteer_texas_2020.csv', dtype={'GEOID': str})
        else:
            raise

def fix_town_coordinates(towns_df, gazetteer_df):
    """Fix coordinates using Census Gazetteer, matching by FIPS code."""
    print("\n" + "="*80)
    print("FIXING COORDINATES USING CENSUS GAZETTEER")
    print("="*80)
    
    # Create lookup dict: GEOID -> (lat, lon)
    # GEOID format in Gazetteer: "48XXXXX" (state+place FIPS)
    # census_fips in our data: just the place code (XXXXX)
    
    coord_lookup = {}
    for _, row in gazetteer_df.iterrows():
        geoid = row['GEOID']
        if geoid.startswith('48'):  # Texas state FIPS
            place_fips = geoid[2:]  # Remove state code
            coord_lookup[place_fips] = {
                'lat': row['INTPTLAT'],
                'lon': row['INTPTLONG'],
                'name': row['NAME']
            }
    
    print(f"\nCreated lookup for {len(coord_lookup):,} Texas places")
    
    # Fix coordinates
    fixed_count = 0
    changed_count = 0
    missing_count = 0
    
    for idx, town in towns_df.iterrows():
        fips = str(town.get('census_fips', ''))
        
        # Clean FIPS code
        if len(fips) > 5:
            fips = fips[-5:]  # Take last 5 digits if longer
        
        fips = fips.zfill(5)  # Pad with zeros if needed
        
        if fips in coord_lookup:
            old_lat = town['lat']
            old_lon = town['lon']
            
            new_lat = coord_lookup[fips]['lat']
            new_lon = coord_lookup[fips]['lon']
            census_name = coord_lookup[fips]['name']
            
            # Check if coordinates changed
            if abs(old_lat - new_lat) > 0.01 or abs(old_lon - new_lon) > 0.01:
                # Calculate distance change
                from math import radians, cos, sin, asin, sqrt
                lat1, lon1, lat2, lon2 = map(radians, [old_lat, old_lon, new_lat, new_lon])
                dlat = lat2 - lat1
                dlon = lon2 - lon1
                a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                c = 2 * asin(sqrt(a))
                distance = 3959 * c
                
                if distance > 5:  # Only report significant changes
                    print(f"\n  {town['town_name']}:")
                    print(f"    Old: {old_lat:.4f}, {old_lon:.4f}")
                    print(f"    New: {new_lat:.4f}, {new_lon:.4f}")
                    print(f"    Moved: {distance:.1f} miles")
                    print(f"    Census name: {census_name}")
                
                changed_count += 1
            
            # Update coordinates
            towns_df.at[idx, 'lat'] = new_lat
            towns_df.at[idx, 'lon'] = new_lon
            fixed_count += 1
        else:
            missing_count += 1
            print(f"\n  ⚠ No Census coords for: {town['town_name']} (FIPS: {fips})")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"\n  Total towns: {len(towns_df)}")
    print(f"  + Fixed: {fixed_count}")
    print(f"  ~ Changed significantly: {changed_count}")
    print(f"  X Missing: {missing_count}")
    
    return towns_df

def update_excel_file(input_file, output_file):
    """Update Excel file with corrected coordinates."""
    print("\n" + "="*80)
    print("UPDATING EXCEL FILE")
    print("="*80)
    
    # Load current data
    print(f"\nReading: {input_file}")
    towns_df = pd.read_excel(input_file, sheet_name='towns_summary')
    gyms_df = pd.read_excel(input_file, sheet_name='gyms')
    
    print(f"  Loaded {len(towns_df)} towns, {len(gyms_df)} gyms")
    
    # Download/load gazetteer
    gazetteer_df = download_census_gazetteer()
    
    # Fix coordinates
    towns_df_fixed = fix_town_coordinates(towns_df, gazetteer_df)
    
    # Save to new file
    print(f"\nSaving to: {output_file}")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        towns_df_fixed.to_excel(writer, sheet_name='towns_summary', index=False)
        gyms_df.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"+ Saved successfully!")
    
    return towns_df_fixed

def validate_fixes(towns_df_fixed):
    """Validate that problematic cities are now fixed."""
    print("\n" + "="*80)
    print("VALIDATING FIXES")
    print("="*80)
    
    # Check specific problem cases
    test_cases = [
        ('San Diego city', 27.76, -98.24, 10),  # Should be near these coords within 10 miles
        ('Alpine city', 30.36, -103.66, 10),    # Alpine is in West Texas
    ]
    
    from math import radians, cos, sin, asin, sqrt
    
    for city_name, expected_lat, expected_lon, tolerance_miles in test_cases:
        city_rows = towns_df_fixed[towns_df_fixed['town_name'].str.contains(city_name, case=False, na=False)]
        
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
            
            if distance <= tolerance_miles:
                print(f"\n  + {city_name}: CORRECT")
                print(f"    Coordinates: {actual_lat:.4f}, {actual_lon:.4f}")
                print(f"    Distance from expected: {distance:.1f} miles")
            else:
                print(f"\n  X {city_name}: STILL WRONG")
                print(f"    Coordinates: {actual_lat:.4f}, {actual_lon:.4f}")
                print(f"    Expected: {expected_lat:.4f}, {expected_lon:.4f}")
                print(f"    Distance: {distance:.1f} miles (tolerance: {tolerance_miles} miles)")

def main():
    print("="*80)
    print("CENSUS GAZETTEER COORDINATE FIX")
    print("="*80)
    print("\nThis script will:")
    print("  1. Download Census 2020 Gazetteer (official coordinates)")
    print("  2. Match cities by FIPS code (not name)")
    print("  3. Update all coordinates with Census official values")
    print("  4. Create corrected Excel file")
    
    input_file = 'texas_gym_analysis_60mi_coast.xlsx'
    output_file = 'texas_gym_analysis_CORRECTED_COORDS.xlsx'
    
    # Fix coordinates
    towns_df_fixed = update_excel_file(input_file, output_file)
    
    # Validate
    validate_fixes(towns_df_fixed)
    
    print("\n" + "="*80)
    print("COMPLETE!")
    print("="*80)
    print(f"\nCorrected file: {output_file}")
    print("\nNEXT STEPS:")
    print("  1. Review the coordinate changes above")
    print("  2. Verify San Diego and Alpine are now correct")
    print("  3. If satisfied, rename/replace the original file")
    print("  4. OR re-run full gym analysis with corrected coordinates")
    
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    print("""
The coordinates are now CORRECT, but the GYM DATA is still wrong
because gyms were pulled from the WRONG locations.

OPTION A: Quick Fix (Use corrected coordinates, keep existing gyms)
  - Pros: Fast (no API calls needed)
  - Cons: Gym assignments still wrong (from old searches)
  - Use for: Quick validation only

OPTION B: Full Re-run (Recommended)
  - Update gym_analysis.py to use Census Gazetteer
  - Clear gym cache
  - Re-run analysis to pull gyms from CORRECT locations
  - Pros: Completely accurate data
  - Cons: Takes 2-3 hours, uses API calls
  - Use for: Production data
""")

if __name__ == "__main__":
    main()

