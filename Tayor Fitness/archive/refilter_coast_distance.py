#!/usr/bin/env python3
"""Re-filter existing data using 60-mile straight-line coast distance."""

import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the great circle distance in miles."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

def main():
    print("="*80)
    print("RE-FILTERING CITIES BY 60-MILE STRAIGHT-LINE COAST DISTANCE")
    print("="*80)
    
    # Load existing data
    print("\nLoading existing data...")
    towns_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
    gyms_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
    
    print(f"Current data: {len(towns_df)} towns, {len(gyms_df)} gyms")
    
    # Texas coastline points
    coast_points = [
        (25.90, -97.50), (26.30, -97.40), (26.50, -97.20),
        (27.80, -97.40), (28.45, -96.60), (28.65, -96.38),
        (29.31, -94.80), (29.76, -94.83), (29.90, -93.93), (30.06, -93.87)
    ]
    
    # Calculate straight-line distances
    print("\nCalculating straight-line distances to coast...")
    towns_df['straight_line_miles_to_coast'] = towns_df.apply(
        lambda row: min([
            haversine_distance(row['lat'], row['lon'], clat, clon)
            for clat, clon in coast_points
        ]),
        axis=1
    )
    
    # Filter towns >= 60 miles from coast
    filtered_towns = towns_df[towns_df['straight_line_miles_to_coast'] >= 60].copy()
    
    print(f"\nFiltered to {len(filtered_towns)} towns (>= 60 miles from coast)")
    print(f"Excluded {len(towns_df) - len(filtered_towns)} towns (< 60 miles from coast)")
    
    # Filter gyms to only those from filtered towns
    filtered_town_names = set(filtered_towns['town_name'].unique())
    
    # Keep gyms from analyzing towns that passed the filter
    filtered_gyms = gyms_df[
        gyms_df['analyzed_from_city'].isin(filtered_town_names)
    ].copy()
    
    print(f"\nFiltered to {len(filtered_gyms)} gyms (from qualifying towns)")
    print(f"Excluded {len(gyms_df) - len(filtered_gyms)} gyms (from excluded towns)")
    
    # Save to new Excel file
    print("\n" + "="*80)
    print("SAVING FILTERED DATA")
    print("="*80)
    
    output_file = 'texas_gym_analysis_60mi_coast.xlsx'
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        filtered_towns.to_excel(writer, sheet_name='towns_summary', index=False)
        filtered_gyms.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"\nSaved to: {output_file}")
    print(f"  - {len(filtered_towns)} towns")
    print(f"  - {len(filtered_gyms)} gyms")
    
    # Show excluded cities
    excluded_towns = towns_df[towns_df['straight_line_miles_to_coast'] < 60].sort_values('straight_line_miles_to_coast')
    
    print("\n" + "="*80)
    print(f"EXCLUDED CITIES (< 60 miles from coast): {len(excluded_towns)}")
    print("="*80)
    
    print(f"\n{'City':<30s} {'Distance to Coast':>20s}")
    print("-"*80)
    for _, town in excluded_towns.head(20).iterrows():
        city = town['town_name'][:28]
        dist = f"{town['straight_line_miles_to_coast']:.1f} mi"
        print(f"{city:<30s} {dist:>20s}")
    
    if len(excluded_towns) > 20:
        print(f"\n... and {len(excluded_towns) - 20} more cities")
    
    print("\n" + "="*80)
    print("COMPLETE")
    print("="*80)
    print(f"\nYou now have clean data filtered by 60-mile straight-line coast distance.")
    print(f"Use '{output_file}' for your analysis.")

if __name__ == "__main__":
    main()

