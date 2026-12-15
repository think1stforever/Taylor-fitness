#!/usr/bin/env python3
"""
Create manual coordinate corrections for problematic cities.
Uses known correct coordinates for cities with geocoding issues.
"""

import pandas as pd
import json

# Manual coordinate corrections for cities with known geocoding issues
# Source: Google Maps, official city websites, or verified mapping services
# Format: (city_name_pattern, correct_lat, correct_lon, notes)

MANUAL_CORRECTIONS = {
    # Cities verified to have wrong coordinates
    'Alpine city': (30.3583, -103.6614, 'Alpine, Brewster County, West Texas (Big Bend)'),
    'Killeen city': (31.1171, -97.7278, 'Killeen, Bell County, Central Texas (Fort Hood area)'),
    'San Diego city': (27.7606, -98.2392, 'San Diego, Duval County, South Texas'),
    
    # Add more as we discover them - these are examples
    # Format matches Census place names (includes "city", "town", or "CDP")
}

def apply_manual_corrections(towns_df):
    """Apply manual coordinate corrections to problematic cities."""
    
    print("="*80)
    print("APPLYING MANUAL COORDINATE CORRECTIONS")
    print("="*80)
    
    print(f"\nTotal cities to check: {len(towns_df)}")
    print(f"Manual corrections available: {len(MANUAL_CORRECTIONS)}")
    
    corrected_count = 0
    
    for city_pattern, (correct_lat, correct_lon, notes) in MANUAL_CORRECTIONS.items():
        # Find matching city
        matching = towns_df[towns_df['town_name'] == city_pattern]
        
        if len(matching) > 0:
            idx = matching.index[0]
            old_lat = towns_df.at[idx, 'lat']
            old_lon = towns_df.at[idx, 'lon']
            
            # Calculate distance change
            from math import radians, cos, sin, asin, sqrt
            lat1, lon1, lat2, lon2 = map(radians, [old_lat, old_lon, correct_lat, correct_lon])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            distance = 3959 * c
            
            print(f"\n{city_pattern}:")
            print(f"  Notes: {notes}")
            print(f"  Old: {old_lat:.4f}, {old_lon:.4f}")
            print(f"  New: {correct_lat:.4f}, {correct_lon:.4f}")
            print(f"  Distance changed: {distance:.1f} miles")
            
            # Apply correction
            towns_df.at[idx, 'lat'] = correct_lat
            towns_df.at[idx, 'lon'] = correct_lon
            corrected_count += 1
            print(f"  + CORRECTED")
        else:
            print(f"\n{city_pattern}: Not found in dataset (may be filtered out)")
    
    print(f"\n" + "="*80)
    print(f"Applied {corrected_count} manual corrections")
    print("="*80)
    
    return towns_df

def main():
    print("="*80)
    print("MANUAL COORDINATE CORRECTION TOOL")
    print("="*80)
    
    # Load current analysis
    input_file = 'texas_gym_analysis.xlsx'
    output_file = 'texas_gym_analysis_MANUALLY_CORRECTED.xlsx'
    
    print(f"\nLoading: {input_file}")
    towns_df = pd.read_excel(input_file, sheet_name='towns_summary')
    gyms_df = pd.read_excel(input_file, sheet_name='gyms')
    
    print(f"  Towns: {len(towns_df)}")
    print(f"  Gyms: {len(gyms_df)}")
    
    # Apply corrections
    towns_df_corrected = apply_manual_corrections(towns_df)
    
    # Save
    print(f"\nSaving to: {output_file}")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        towns_df_corrected.to_excel(writer, sheet_name='towns_summary', index=False)
        gyms_df.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"+ Saved!")
    
    print("\n" + "="*80)
    print("IMPORTANT NOTE")
    print("="*80)
    print("""
This file now has CORRECTED coordinates for the 3 problem cities.

HOWEVER: The gym data was pulled from the WRONG locations.

To get fully accurate gym data, you need to:
1. Use this file as reference for correct coordinates
2. Clear gym caches for these 3 cities only
3. Re-run gym searches for just these cities

OR accept that Alpine and Killeen data is from wrong locations.
""")

if __name__ == "__main__":
    main()

