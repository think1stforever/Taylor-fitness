#!/usr/bin/env python3
"""Verify that gyms are actually within 20 miles of their assigned city's City Hall."""

import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the great circle distance in miles between two points on earth."""
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    # Radius of earth in miles
    miles = 3959 * c
    return miles

def main():
    print("="*80)
    print("VERIFYING GYM DISTANCES FROM CITY HALLS")
    print("="*80)
    
    # Load data
    print("\nLoading data from texas_gym_analysis.xlsx...")
    towns_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
    gyms_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
    
    print(f"Loaded {len(towns_df)} towns and {len(gyms_df)} gyms")
    
    # Create city lookup with City Hall coordinates
    city_coords = {}
    for _, town in towns_df.iterrows():
        city_name = town['town_name']
        city_coords[city_name] = {
            'lat': town['lat'],
            'lon': town['lon']
        }
    
    print("\nCalculating actual distances for all gyms...")
    
    # Calculate actual distances
    issues = []
    distance_stats = {
        'within_20': 0,
        '20_to_30': 0,
        '30_to_50': 0,
        'over_50': 0
    }
    
    for idx, gym in gyms_df.iterrows():
        analyzed_from = gym.get('analyzed_from_city', gym.get('town_name'))
        
        if analyzed_from not in city_coords:
            continue
        
        city_hall_lat = city_coords[analyzed_from]['lat']
        city_hall_lon = city_coords[analyzed_from]['lon']
        gym_lat = gym['lat']
        gym_lon = gym['lon']
        
        # Calculate actual distance
        actual_distance = haversine_distance(city_hall_lat, city_hall_lon, gym_lat, gym_lon)
        
        # Categorize
        if actual_distance <= 20:
            distance_stats['within_20'] += 1
        elif actual_distance <= 30:
            distance_stats['20_to_30'] += 1
        elif actual_distance <= 50:
            distance_stats['30_to_50'] += 1
        else:
            distance_stats['over_50'] += 1
        
        # Flag if over 20 miles
        if actual_distance > 20:
            issues.append({
                'gym_name': gym['gym_name'],
                'gym_address': gym.get('address', 'N/A'),
                'actual_city': gym.get('actual_city', 'N/A'),
                'analyzed_from_city': analyzed_from,
                'gym_lat': gym_lat,
                'gym_lon': gym_lon,
                'city_hall_lat': city_hall_lat,
                'city_hall_lon': city_hall_lon,
                'distance_miles': actual_distance
            })
    
    print("\n" + "="*80)
    print("DISTANCE VERIFICATION RESULTS")
    print("="*80)
    
    total_gyms = sum(distance_stats.values())
    print(f"\nTotal gyms analyzed: {total_gyms:,}")
    print(f"\n  Within 20 miles:    {distance_stats['within_20']:,} ({distance_stats['within_20']/total_gyms*100:.1f}%)")
    print(f"  20-30 miles:        {distance_stats['20_to_30']:,} ({distance_stats['20_to_30']/total_gyms*100:.1f}%)")
    print(f"  30-50 miles:        {distance_stats['30_to_50']:,} ({distance_stats['30_to_50']/total_gyms*100:.1f}%)")
    print(f"  Over 50 miles:      {distance_stats['over_50']:,} ({distance_stats['over_50']/total_gyms*100:.1f}%)")
    
    if len(issues) > 0:
        print("\n" + "="*80)
        print(f"PROBLEMATIC GYMS: {len(issues)} gyms beyond 20-mile radius")
        print("="*80)
        
        # Sort by distance (worst first)
        issues_df = pd.DataFrame(issues).sort_values('distance_miles', ascending=False)
        
        # Show top 20 worst offenders
        print(f"\nTop 20 Worst Offenders:")
        print(f"\n{'Gym Name':<35s} {'Analyzed From':<25s} {'Distance':>10s}")
        print("-"*80)
        
        for idx, issue in issues_df.head(20).iterrows():
            gym_name = issue['gym_name'][:33]
            city = issue['analyzed_from_city'][:23]
            distance = f"{issue['distance_miles']:.1f} mi"
            print(f"{gym_name:<35s} {city:<25s} {distance:>10s}")
        
        # Show breakdown by analyzed city
        print("\n" + "="*80)
        print("CITIES WITH MOST OUT-OF-RANGE GYMS")
        print("="*80)
        
        city_issues = issues_df.groupby('analyzed_from_city').agg({
            'gym_name': 'count',
            'distance_miles': ['mean', 'max']
        }).round(1)
        city_issues.columns = ['count', 'avg_distance', 'max_distance']
        city_issues = city_issues.sort_values('count', ascending=False).head(15)
        
        print(f"\n{'City':<30s} {'Out-of-Range':>12s} {'Avg Dist':>10s} {'Max Dist':>10s}")
        print("-"*80)
        for city, row in city_issues.iterrows():
            print(f"{city[:28]:<30s} {int(row['count']):>12d} {row['avg_distance']:>9.1f}mi {row['max_distance']:>9.1f}mi")
        
        # Save detailed report
        print("\n" + "="*80)
        print("SAVING DETAILED REPORT")
        print("="*80)
        
        issues_df.to_csv('gym_distance_issues.csv', index=False)
        print(f"\nDetailed report saved to: gym_distance_issues.csv")
        print(f"Total problematic gyms: {len(issues_df)}")
    else:
        print("\n✓ All gyms are within 20-mile radius!")
    
    print("\n" + "="*80)
    print("ROOT CAUSE ANALYSIS")
    print("="*80)
    print("""
LIKELY CAUSES:
1. Gym was pulled in 20-mile radius from City Hall, BUT
   - Assigned to wrong city based on address parsing
   - Example: Dallas gym 18mi from Dallas City Hall, but assigned to Garland
   
2. Coast boundary issues
   - Some "inland" cities might actually be close to coast
   - 60-minute drive vs straight-line distance mismatch
   
3. Data collection artifacts
   - HERE API returned gyms outside requested radius
   - Radius search centered on wrong coordinates

RECOMMENDATION:
- Filter gyms to ONLY those within actual 20-mile radius
- Re-assign gyms to correct city based on closest City Hall
- Verify coast distance using straight-line miles, not drive time
""")

if __name__ == "__main__":
    main()

