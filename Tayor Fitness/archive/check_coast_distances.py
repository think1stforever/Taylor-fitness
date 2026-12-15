#!/usr/bin/env python3
"""Analyze current coast distances and prepare for 60-mile straight-line filter."""

import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the great circle distance in miles between two points."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c  # Earth radius in miles

def main():
    print("="*80)
    print("COAST DISTANCE ANALYSIS")
    print("="*80)
    
    # Load current data
    print("\nLoading texas_gym_analysis.xlsx...")
    df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
    print(f"Loaded {len(df)} towns")
    
    # Define Texas coastline key points (rough approximation)
    # Using major coastal cities as reference points
    coast_points = [
        (25.90, -97.50),  # Brownsville
        (26.30, -97.40),  # Port Isabel  
        (26.50, -97.20),  # South Padre Island
        (27.80, -97.40),  # Corpus Christi
        (28.45, -96.60),  # Rockport
        (28.65, -96.38),  # Port Lavaca
        (29.31, -94.80),  # Galveston
        (29.76, -94.83),  # Texas City
        (29.90, -93.93),  # Freeport
        (30.06, -93.87)   # Port Arthur / Sabine Pass
    ]
    
    print("\nCalculating straight-line distances to nearest coast point...")
    
    straight_line_distances = []
    
    for _, town in df.iterrows():
        town_lat = town['lat']
        town_lon = town['lon']
        
        # Find minimum distance to any coast point
        min_distance = min([
            haversine_distance(town_lat, town_lon, coast_lat, coast_lon)
            for coast_lat, coast_lon in coast_points
        ])
        
        straight_line_distances.append({
            'town_name': town['town_name'],
            'lat': town_lat,
            'lon': town_lon,
            'drive_minutes_current': town.get('drive_minutes_to_coast', None),
            'straight_line_miles': min_distance
        })
    
    # Create DataFrame
    results_df = pd.DataFrame(straight_line_distances)
    
    print("\n" + "="*80)
    print("COMPARISON: DRIVE TIME vs STRAIGHT-LINE DISTANCE")
    print("="*80)
    
    # Show current filter (60min drive)
    current_filtered = df[df.get('drive_minutes_to_coast', 999) >= 60]
    print(f"\nCurrent filter (60min+ drive time):")
    print(f"  Cities passing filter: {len(current_filtered)}")
    
    # Show proposed filter (60mi straight-line)
    proposed_filtered = results_df[results_df['straight_line_miles'] >= 60]
    print(f"\nProposed filter (60mi+ straight-line):")
    print(f"  Cities passing filter: {len(proposed_filtered)}")
    
    # Distribution of straight-line distances
    print("\n" + "="*80)
    print("STRAIGHT-LINE DISTANCE DISTRIBUTION")
    print("="*80)
    
    bins = [0, 30, 60, 100, 150, 200, 300, 1000]
    labels = ['<30mi', '30-60mi', '60-100mi', '100-150mi', '150-200mi', '200-300mi', '>300mi']
    
    results_df['distance_bin'] = pd.cut(results_df['straight_line_miles'], bins=bins, labels=labels)
    
    dist_counts = results_df['distance_bin'].value_counts().sort_index()
    
    print(f"\n{'Distance Range':<15s} {'Count':>8s} {'Percentage':>12s}")
    print("-"*80)
    for dist_range, count in dist_counts.items():
        pct = (count / len(results_df)) * 100
        print(f"{dist_range:<15s} {count:>8d} {pct:>11.1f}%")
    
    # Show cities close to 60-mile threshold
    print("\n" + "="*80)
    print("CITIES NEAR 60-MILE THRESHOLD (50-70 miles)")
    print("="*80)
    
    threshold_cities = results_df[
        (results_df['straight_line_miles'] >= 50) & 
        (results_df['straight_line_miles'] <= 70)
    ].sort_values('straight_line_miles')
    
    print(f"\n{'City':<30s} {'Straight-Line':>15s} {'Current Drive':>15s}")
    print("-"*80)
    for _, city in threshold_cities.head(20).iterrows():
        city_name = city['town_name'][:28]
        straight = f"{city['straight_line_miles']:.1f} mi"
        drive = f"{city['drive_minutes_current']:.0f} min" if pd.notna(city['drive_minutes_current']) else "N/A"
        print(f"{city_name:<30s} {straight:>15s} {drive:>15s}")
    
    # Show most coastal cities
    print("\n" + "="*80)
    print("MOST COASTAL CITIES (Top 20)")
    print("="*80)
    
    coastal_cities = results_df.sort_values('straight_line_miles').head(20)
    
    print(f"\n{'City':<30s} {'Distance to Coast':>18s}")
    print("-"*80)
    for _, city in coastal_cities.iterrows():
        city_name = city['town_name'][:28]
        distance = f"{city['straight_line_miles']:.1f} mi"
        print(f"{city_name:<30s} {distance:>18s}")
    
    # Save results
    results_df.to_csv('coast_distance_analysis.csv', index=False)
    print("\n" + "="*80)
    print("Results saved to: coast_distance_analysis.csv")
    print("="*80)
    
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    print(f"""
Current: {len(current_filtered)} cities pass 60-minute drive filter
Proposed: {len(proposed_filtered)} cities pass 60-mile straight-line filter

BENEFITS OF STRAIGHT-LINE DISTANCE:
  1. Objective and reproducible (no API dependencies)
  2. Faster to calculate (no routing API calls)
  3. More stable (doesn't change with traffic patterns)
  4. Easier to verify manually on a map

NEXT STEP:
Run the update script to:
  1. Calculate straight-line distances for all cities
  2. Filter to cities >= 60 miles from coast
  3. Re-export Excel with updated data
""")

if __name__ == "__main__":
    main()

