#!/usr/bin/env python3
"""
Fix geocoding errors by using Census Bureau's official Gazetteer coordinates.
Download and use authoritative coordinates matched by FIPS code.
"""

import pandas as pd
import requests
import io
from typing import Dict

def download_census_gazetteer() -> pd.DataFrame:
    """Download Census Bureau's 2020 Gazetteer file with official coordinates."""
    print("="*80)
    print("DOWNLOADING CENSUS GAZETTEER FILE")
    print("="*80)
    
    # Census Gazetteer file - official coordinates for all US places
    url = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/2020_gaz_place_national.txt"
    
    print(f"\nDownloading from: {url}")
    print("This may take a moment...")
    
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        
        # Read tab-delimited file
        df = pd.read_csv(io.StringIO(response.text), sep='\t', encoding='latin1')
        
        print(f"\nDownloaded successfully!")
        print(f"Total US places: {len(df):,}")
        
        # Filter to Texas only (USPS = TX)
        texas_df = df[df['USPS'] == 'TX'].copy()
        
        print(f"Texas places: {len(texas_df):,}")
        
        # Save locally for future use
        texas_df.to_csv('census_gazetteer_texas.csv', index=False)
        print(f"\nSaved to: census_gazetteer_texas.csv")
        
        return texas_df
        
    except Exception as e:
        print(f"\nError downloading gazetteer: {e}")
        print("\nTrying backup method...")
        
        # Backup: Try to load from local cache
        try:
            texas_df = pd.read_csv('census_gazetteer_texas.csv')
            print(f"Loaded from cache: {len(texas_df)} Texas places")
            return texas_df
        except:
            print("No cached file found. Please check internet connection.")
            return None

def build_fips_coordinate_lookup(gazetteer_df: pd.DataFrame) -> Dict:
    """Build lookup dictionary from FIPS code to coordinates."""
    print("\n" + "="*80)
    print("BUILDING FIPS → COORDINATE LOOKUP")
    print("="*80)
    
    fips_lookup = {}
    
    for _, row in gazetteer_df.iterrows():
        # GEOID is the full FIPS code (state + place)
        geoid = str(row['GEOID'])
        
        # Extract place FIPS (last 5 digits)
        if len(geoid) >= 7:
            state_fips = geoid[:2]
            place_fips = geoid[2:]
            
            if state_fips == '48':  # Texas
                fips_lookup[place_fips] = {
                    'name': row['NAME'],
                    'lat': row['INTPTLAT'],
                    'lon': row['INTPTLONG'],
                    'population': row.get('POP20', 0)
                }
    
    print(f"\nBuilt lookup for {len(fips_lookup)} Texas places")
    return fips_lookup

def fix_town_coordinates(towns_df: pd.DataFrame, fips_lookup: Dict) -> pd.DataFrame:
    """Fix coordinates in towns dataframe using Census Gazetteer."""
    print("\n" + "="*80)
    print("FIXING TOWN COORDINATES")
    print("="*80)
    
    fixed_count = 0
    no_match_count = 0
    already_correct = 0
    
    for idx, town in towns_df.iterrows():
        town_name = town['town_name']
        census_fips = str(town.get('census_fips', ''))
        
        if not census_fips or census_fips == 'nan':
            print(f"  {town_name}: No FIPS code - skipping")
            no_match_count += 1
            continue
        
        # Extract place FIPS (remove state prefix if present)
        if len(census_fips) >= 5:
            place_fips = census_fips if len(census_fips) == 5 else census_fips[2:]
        else:
            place_fips = census_fips.zfill(5)  # Pad with zeros if needed
        
        # Look up in gazetteer
        if place_fips in fips_lookup:
            gazetteer_data = fips_lookup[place_fips]
            
            # Check if coordinates are different
            old_lat = town['lat']
            old_lon = town['lon']
            new_lat = gazetteer_data['lat']
            new_lon = gazetteer_data['lon']
            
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
            
            if distance_change > 1.0:  # More than 1 mile difference
                print(f"  {town_name}: Fixing coordinates (moved {distance_change:.1f} miles)")
                print(f"    Old: {old_lat:.4f}, {old_lon:.4f}")
                print(f"    New: {new_lat:.4f}, {new_lon:.4f}")
                
                towns_df.at[idx, 'lat'] = new_lat
                towns_df.at[idx, 'lon'] = new_lon
                fixed_count += 1
            else:
                already_correct += 1
        else:
            print(f"  {town_name}: FIPS {place_fips} not found in gazetteer")
            no_match_count += 1
    
    print(f"\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"  Fixed: {fixed_count}")
    print(f"  Already correct: {already_correct}")
    print(f"  No match found: {no_match_count}")
    
    return towns_df

def main():
    print("="*80)
    print("CENSUS GAZETTEER COORDINATE FIX")
    print("="*80)
    print("\nThis script will:")
    print("  1. Download official Census Bureau coordinates")
    print("  2. Match by FIPS code (not name!)")
    print("  3. Update all town coordinates")
    print("  4. Save corrected dataset")
    
    # Step 1: Download gazetteer
    gazetteer_df = download_census_gazetteer()
    
    if gazetteer_df is None:
        print("\nERROR: Could not download gazetteer. Exiting.")
        return
    
    # Step 2: Build FIPS lookup
    fips_lookup = build_fips_coordinate_lookup(gazetteer_df)
    
    # Step 3: Load current towns data
    print("\n" + "="*80)
    print("LOADING CURRENT TOWNS DATA")
    print("="*80)
    
    towns_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')
    print(f"\nLoaded {len(towns_df)} towns")
    
    # Step 4: Fix coordinates
    towns_df_fixed = fix_town_coordinates(towns_df.copy(), fips_lookup)
    
    # Step 5: Save corrected data
    print("\n" + "="*80)
    print("SAVING CORRECTED DATA")
    print("="*80)
    
    # Save just the towns with corrected coordinates
    towns_df_fixed.to_csv('towns_with_corrected_coordinates.csv', index=False)
    print(f"\nSaved to: towns_with_corrected_coordinates.csv")
    
    # Step 6: Validation - check previously problematic cities
    print("\n" + "="*80)
    print("VALIDATION CHECK")
    print("="*80)
    
    # Load geocoding errors list
    try:
        errors_df = pd.read_csv('geocoding_errors.csv')
        print(f"\nChecking {len(errors_df)} previously problematic cities...")
        
        for _, err in errors_df.head(10).iterrows():
            city_name = err['analyzing_city']
            town_row = towns_df_fixed[towns_df_fixed['town_name'] == city_name]
            
            if len(town_row) > 0:
                town = town_row.iloc[0]
                print(f"\n{city_name}:")
                print(f"  New coordinates: {town['lat']:.4f}, {town['lon']:.4f}")
                print(f"  (Previously was finding {err['top_actual_city']} gyms)")
    except:
        print("\nNo previous error list found for validation")
    
    print("\n" + "="*80)
    print("NEXT STEPS")
    print("="*80)
    print("""
CORRECTED COORDINATES READY!

To apply the fix:

1. BACKUP current data (if not already done)
   
2. RE-RUN gym analysis with corrected coordinates:
   - Update gym_analysis.py to use Census gazetteer
   - OR manually update the coordinates in your dataset
   
3. VALIDATE results:
   - Check that San Diego finds San Diego gyms
   - Check that Alpine finds Alpine gyms (West Texas)
   - Verify all 127 previously wrong cities

4. RE-RUN population projections:
   - Use the corrected gym counts
   - Update investment analysis

The file 'towns_with_corrected_coordinates.csv' contains all cities
with their official Census Bureau coordinates.
""")

if __name__ == "__main__":
    main()

