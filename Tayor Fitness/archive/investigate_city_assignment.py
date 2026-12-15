#!/usr/bin/env python3
"""Investigate the Rio Grande City / San Diego Texas gym assignment issue."""

import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in miles."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

def main():
    print("="*80)
    print("INVESTIGATING RIO GRANDE CITY / SAN DIEGO TEXAS ISSUE")
    print("="*80)
    
    # Load data
    print("\nLoading data...")
    towns_df = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='towns_with_projections')
    gyms_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')
    
    # Find Rio Grande City and San Diego
    rio_grande = towns_df[towns_df['town_name'].str.contains('Rio Grande', case=False, na=False)]
    san_diego = towns_df[towns_df['town_name'].str.contains('San Diego', case=False, na=False)]
    
    print("\n" + "="*80)
    print("CITY INFORMATION")
    print("="*80)
    
    if len(rio_grande) > 0:
        rio = rio_grande.iloc[0]
        print(f"\nRio Grande City:")
        print(f"  Coordinates: {rio['lat']:.4f}, {rio['lon']:.4f}")
        print(f"  Population: {rio.get('population', 'N/A')}")
    else:
        print("\nRio Grande City: NOT FOUND in dataset")
        rio = None
    
    if len(san_diego) > 0:
        san = san_diego.iloc[0]
        print(f"\nSan Diego city:")
        print(f"  Coordinates: {san['lat']:.4f}, {san['lon']:.4f}")
        print(f"  Population: {san.get('population', 'N/A')}")
    else:
        print("\nSan Diego city: NOT FOUND in dataset")
        san = None
    
    # Calculate distance between them
    if rio is not None and san is not None:
        distance = haversine_distance(rio['lat'], rio['lon'], san['lat'], san['lon'])
        print(f"\n" + "="*80)
        print(f"DISTANCE: {distance:.1f} miles")
        print("="*80)
        print(f"\nRio Grande City and San Diego are {distance:.1f} miles apart")
        print(f"This is {'LESS' if distance < 20 else 'MORE'} than 20 miles")
    
    # Find gyms assigned to Rio Grande City
    print("\n" + "="*80)
    print("GYMS ASSIGNED TO RIO GRANDE CITY")
    print("="*80)
    
    rio_gyms = gyms_df[gyms_df['town_name'].str.contains('Rio Grande', case=False, na=False)]
    
    print(f"\nFound {len(rio_gyms)} gyms assigned to Rio Grande City")
    
    if len(rio_gyms) > 0:
        print(f"\n{'Gym Name':<40s} {'Address':<60s}")
        print("-"*110)
        for _, gym in rio_gyms.head(20).iterrows():
            name = str(gym.get('gym_name', 'N/A'))[:38]
            address = str(gym.get('address', 'N/A'))[:58]
            print(f"{name:<40s} {address:<60s}")
    
    # Check if any are in San Diego
    print("\n" + "="*80)
    print("CHECKING FOR SAN DIEGO ADDRESSES")
    print("="*80)
    
    san_diego_gyms = rio_gyms[
        rio_gyms['address'].str.contains('San Diego', case=False, na=False)
    ]
    
    print(f"\nFound {len(san_diego_gyms)} gyms with 'San Diego' in address")
    
    if len(san_diego_gyms) > 0:
        print("\nPROBLEM CONFIRMED!")
        print("\nThese gyms are in San Diego but assigned to Rio Grande City:")
        print(f"\n{'Gym Name':<40s} {'City in Address':<25s} {'Assigned To':<25s}")
        print("-"*100)
        
        for _, gym in san_diego_gyms.iterrows():
            name = str(gym.get('gym_name', 'N/A'))[:38]
            
            # Extract city from address
            address = str(gym.get('address', ''))
            parts = [p.strip() for p in address.split(',')]
            city_in_addr = 'Unknown'
            for i, part in enumerate(parts):
                if 'TX' in part.upper() or 'TEXAS' in part.upper():
                    if i > 0:
                        city_in_addr = parts[i-1]
                        break
            
            assigned_to = gym.get('town_name', 'N/A')
            
            print(f"{name:<40s} {city_in_addr:<25s} {assigned_to:<25s}")
        
        # Calculate distances from Rio Grande City Hall
        if rio is not None:
            print("\n" + "="*80)
            print("DISTANCE FROM RIO GRANDE CITY HALL")
            print("="*80)
            
            print(f"\n{'Gym Name':<40s} {'Distance from Rio Grande':>25s}")
            print("-"*80)
            
            for _, gym in san_diego_gyms.iterrows():
                name = str(gym.get('gym_name', 'N/A'))[:38]
                gym_lat = gym.get('lat')
                gym_lon = gym.get('lon')
                
                if pd.notna(gym_lat) and pd.notna(gym_lon):
                    dist = haversine_distance(rio['lat'], rio['lon'], gym_lat, gym_lon)
                    print(f"{name:<40s} {dist:>24.1f} mi")
    
    # Check analyzed_from_city column
    print("\n" + "="*80)
    print("CHECKING 'analyzed_from_city' COLUMN")
    print("="*80)
    
    if 'analyzed_from_city' in gyms_df.columns:
        rio_analyzed = gyms_df[
            gyms_df['analyzed_from_city'].str.contains('Rio Grande', case=False, na=False)
        ]
        
        print(f"\nGyms where analyzed_from_city = Rio Grande: {len(rio_analyzed)}")
        
        # Check which have San Diego in address
        san_diego_analyzed = rio_analyzed[
            rio_analyzed['address'].str.contains('San Diego', case=False, na=False)
        ]
        
        print(f"  Of these, {len(san_diego_analyzed)} have 'San Diego' in address")
    else:
        print("\n'analyzed_from_city' column not found")
    
    # Check actual_city column
    if 'actual_city' in gyms_df.columns:
        print("\n" + "="*80)
        print("CHECKING 'actual_city' COLUMN")
        print("="*80)
        
        rio_gyms_with_actual = rio_gyms[rio_gyms['actual_city'].notna()]
        
        print(f"\nRio Grande gyms with actual_city populated: {len(rio_gyms_with_actual)}")
        
        if len(rio_gyms_with_actual) > 0:
            print("\nActual cities found:")
            actual_cities = rio_gyms_with_actual['actual_city'].value_counts()
            for city, count in actual_cities.items():
                print(f"  {city}: {count} gyms")
    
    print("\n" + "="*80)
    print("ROOT CAUSE ANALYSIS")
    print("="*80)
    print("""
ISSUE IDENTIFIED:
The system is assigning gyms to the wrong city (town_name column) based on
which city's 20-mile search radius they fell into, NOT their actual address.

EXAMPLE:
1. Rio Grande City system searches 20-mile radius from its City Hall
2. San Diego is within or near that 20-mile radius
3. Gyms in San Diego get picked up by Rio Grande's search
4. BUT they get assigned town_name = "Rio Grande City" instead of "San Diego"

PROBLEM WITH CURRENT LOGIC:
The 'actual_city' extraction from address is NOT being used for town_name.
Instead, town_name is set to the ANALYZING city, not the gym's actual city.

SOLUTION NEEDED:
When a gym is found within a city's 20-mile radius:
1. Extract actual city from gym's address
2. Check if that city is ALSO in our analyzed cities list
3. If YES: Assign gym to its actual city (town_name = actual_city)
4. If NO: Only then assign to analyzing city, but mark as "spillover"

This would ensure:
- San Diego gyms get assigned to San Diego (if San Diego is analyzed)
- Only gyms in unanalyzed cities get assigned to nearest analyzed city
""")

if __name__ == "__main__":
    main()

