#!/usr/bin/env python3
"""
Fix coordinates using Census API Geography endpoint.
This provides official internal point coordinates for all Census places.
"""

import pandas as pd
import requests
import time
import json

def get_census_coordinates_for_texas():
    """Get official coordinates for all Texas places from Census API."""
    print("="*80)
    print("FETCHING COORDINATES FROM CENSUS API")
    print("="*80)
    
    # Census API endpoint for place geometry
    # Using the Tiger/Line API which provides geographic coordinates
    base_url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_ACS2020/MapServer/25/query"
    
    print("\nFetching Texas place coordinates from Census TIGERweb API...")
    
    params = {
        'where': "STATE='48'",  # Texas state FIPS
        'outFields': 'NAME,PLACE,BASENAME,INTPTLAT,INTPTLON',
        'f': 'json',
        'returnGeometry': 'false',
        'outSR': '4326'
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        if 'features' in data:
            features = data['features']
            print(f"+ Received {len(features)} Texas places")
            
            # Convert to DataFrame
            places_data = []
            for feature in features:
                attrs = feature['attributes']
                places_data.append({
                    'name': attrs.get('NAME', ''),
                    'basename': attrs.get('BASENAME', ''),
                    'place_fips': attrs.get('PLACE', ''),
                    'lat': float(attrs.get('INTPTLAT', 0)),
                    'lon': float(attrs.get('INTPTLON', 0))
                })
            
            df = pd.DataFrame(places_data)
            
            # Save for future use
            df.to_csv('census_tiger_texas_coords.csv', index=False)
            print(f"+ Saved to: census_tiger_texas_coords.csv")
            
            return df
        else:
            raise Exception("No features returned from Census API")
            
    except Exception as e:
        print(f"X Error: {e}")
        
        # Try to load from cache
        try:
            print("\nAttempting to load cached coordinates...")
            df = pd.read_csv('census_tiger_texas_coords.csv', dtype={'place_fips': str})
            print(f"+ Loaded {len(df)} places from cache")
            return df
        except:
            raise Exception("Could not get coordinates from API or cache")

def fix_coordinates(towns_df, census_coords_df):
    """Fix coordinates by matching FIPS codes."""
    print("\n" + "="*80)
    print("FIXING COORDINATES")
    print("="*80)
    
    # Create lookup dict
    coord_lookup = {}
    for _, row in census_coords_df.iterrows():
        fips = str(row['place_fips']).zfill(5)
        coord_lookup[fips] = {
            'lat': row['lat'],
            'lon': row['lon'],
            'name': row['name']
        }
    
    print(f"\nCreated lookup for {len(coord_lookup)} Texas places")
    
    fixed = 0
    changed = 0
    missing = 0
    
    from math import radians, cos, sin, asin, sqrt
    
    for idx, town in towns_df.iterrows():
        fips = str(town.get('census_fips', ''))
        
        # Extract place FIPS (last 5 digits)
        if len(fips) > 5:
            fips = fips[-5:]
        fips = fips.zfill(5)
        
        if fips in coord_lookup:
            old_lat = town['lat']
            old_lon = town['lon']
            new_lat = coord_lookup[fips]['lat']
            new_lon = coord_lookup[fips]['lon']
            
            # Calculate distance change
            if old_lat and old_lon and new_lat and new_lon:
                lat1, lon1, lat2, lon2 = map(radians, [old_lat, old_lon, new_lat, new_lon])
                dlat = lat2 - lat1
                dlon = lon2 - lon1
                a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                c = 2 * asin(sqrt(a))
                distance = 3959 * c
                
                if distance > 5:
                    print(f"\n  {town['town_name']}:")
                    print(f"    Old: {old_lat:.4f}, {old_lon:.4f}")
                    print(f"    New: {new_lat:.4f}, {new_lon:.4f}")
                    print(f"    Moved: {distance:.1f} miles")
                    changed += 1
            
            # Update
            towns_df.at[idx, 'lat'] = new_lat
            towns_df.at[idx, 'lon'] = new_lon
            fixed += 1
        else:
            missing += 1
            if missing <= 10:  # Only print first 10
                print(f"\n  X No coords for: {town['town_name']} (FIPS: {fips})")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"\n  Total: {len(towns_df)}")
    print(f"  + Fixed: {fixed}")
    print(f"  ~ Changed >5mi: {changed}")
    print(f"  X Missing: {missing}")
    
    return towns_df

def main():
    print("="*80)
    print("CENSUS API COORDINATE FIX")
    print("="*80)
    
    # Load current data
    input_file = 'texas_gym_analysis_60mi_coast.xlsx'
    output_file = 'texas_gym_analysis_CORRECTED_COORDS.xlsx'
    
    print(f"\nLoading: {input_file}")
    towns_df = pd.read_excel(input_file, sheet_name='towns_summary')
    gyms_df = pd.read_excel(input_file, sheet_name='gyms')
    print(f"  Loaded {len(towns_df)} towns, {len(gyms_df)} gyms")
    
    # Get Census coordinates
    census_coords = get_census_coordinates_for_texas()
    
    # Fix coordinates
    towns_df_fixed = fix_coordinates(towns_df, census_coords)
    
    # Save
    print(f"\nSaving to: {output_file}")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        towns_df_fixed.to_excel(writer, sheet_name='towns_summary', index=False)
        gyms_df.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"+ Saved!")
    
    # Validate San Diego
    print("\n" + "="*80)
    print("VALIDATING KEY FIXES")
    print("="*80)
    
    san_diego = towns_df_fixed[towns_df_fixed['town_name'].str.contains('San Diego', case=False, na=False)]
    if len(san_diego) > 0:
        sd = san_diego.iloc[0]
        print(f"\nSan Diego city:")
        print(f"  Coordinates: {sd['lat']:.4f}, {sd['lon']:.4f}")
        print(f"  Expected: ~27.76, -98.24")
        
        from math import radians, cos, sin, asin, sqrt
        lat1, lon1, lat2, lon2 = map(radians, [sd['lat'], sd['lon'], 27.76, -98.24])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        distance = 3959 * c
        
        if distance < 10:
            print(f"  + CORRECT (within {distance:.1f} miles)")
        else:
            print(f"  X STILL WRONG ({distance:.1f} miles off)")
    
    print("\n" + "="*80)
    print("COMPLETE!")
    print("="*80)
    print(f"\nCorrected file saved: {output_file}")
    print("\nNOTE: This file has CORRECT coordinates, but GYM DATA is still from")
    print("wrong locations. For fully correct data, you need to re-run the full")
    print("gym analysis with these corrected coordinates.")

if __name__ == "__main__":
    main()

