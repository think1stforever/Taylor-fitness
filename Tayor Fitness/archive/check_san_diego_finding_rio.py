import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

print("="*80)
print("CHECKING: SAN DIEGO FINDING RIO GRANDE CITY GYMS")
print("="*80)

gyms = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')
towns = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')

# Find San Diego's gyms
san_diego_gyms = gyms[gyms['analyzed_from_city'].str.contains('San Diego', case=False, na=False)]
print(f"\nTotal gyms found by San Diego city search: {len(san_diego_gyms)}")

# Check if any have Rio Grande in their address
rio_in_san_diego = san_diego_gyms[
    san_diego_gyms['address'].str.contains('Rio Grande', case=False, na=False) |
    san_diego_gyms['actual_city'].str.contains('Rio Grande', case=False, na=False)
]

print(f"Of these, with 'Rio Grande' in address or actual_city: {len(rio_in_san_diego)}")

if len(rio_in_san_diego) > 0:
    print("\n" + "="*80)
    print("PROBLEM CONFIRMED!")
    print("="*80)
    
    for idx, gym in rio_in_san_diego.iterrows():
        print(f"\nGym #{idx + 1}:")
        print(f"  Name: {gym['gym_name']}")
        print(f"  Address: {gym['address']}")
        print(f"  Actual City: {gym['actual_city']}")
        print(f"  Analyzed From: {gym['analyzed_from_city']}")
        print(f"  Coordinates: {gym['lat']:.4f}, {gym['lon']:.4f}")
        
        # Get San Diego coordinates
        san_diego_town = towns[towns['town_name'].str.contains('San Diego', case=False, na=False)]
        if len(san_diego_town) > 0:
            san_diego = san_diego_town.iloc[0]
            distance = haversine_distance(gym['lat'], gym['lon'], san_diego['lat'], san_diego['lon'])
            print(f"  Distance from San Diego City Hall: {distance:.1f} miles")
            print(f"  San Diego coords: {san_diego['lat']:.4f}, {san_diego['lon']:.4f}")
            
            if distance > 20:
                print(f"  ** VIOLATION: {distance:.1f} miles > 20 mile limit!")
    
    print("\n" + "="*80)
    print("ROOT CAUSE INVESTIGATION")
    print("="*80)
    
    # Check if there's a coordinate issue
    san_diego_town = towns[towns['town_name'].str.contains('San Diego', case=False, na=False)]
    if len(san_diego_town) > 0:
        san_diego = san_diego_town.iloc[0]
        print(f"\nSan Diego city in dataset:")
        print(f"  Coordinates: {san_diego['lat']:.4f}, {san_diego['lon']:.4f}")
        print(f"  Population: {san_diego.get('population', 'N/A')}")
        
        # Check if these coordinates are correct for San Diego, Texas
        # San Diego, TX should be around 27.76°N, 98.24°W
        expected_lat = 27.76
        expected_lon = -98.24
        coord_error = haversine_distance(san_diego['lat'], san_diego['lon'], expected_lat, expected_lon)
        
        print(f"\n  Expected San Diego, TX coords: {expected_lat}, {expected_lon}")
        print(f"  Coordinate error: {coord_error:.1f} miles")
        
        if coord_error > 50:
            print(f"\n  ** WRONG CITY! These coordinates are NOT San Diego, Texas!")
            print(f"  ** They might be for a different 'San Diego' city")

else:
    print("\nNo Rio Grande gyms found in San Diego's data")
    print("\nActual cities in San Diego's gyms:")
    if len(san_diego_gyms) > 0:
        print(san_diego_gyms['actual_city'].value_counts().head(10))
    else:
        print("No gyms found for San Diego city")

# List all cities with "San Diego" in the name
print("\n" + "="*80)
print("ALL CITIES WITH 'SAN DIEGO' IN NAME")
print("="*80)
san_diego_cities = towns[towns['town_name'].str.contains('San Diego', case=False, na=False)]
for _, city in san_diego_cities.iterrows():
    print(f"\n{city['town_name']}:")
    print(f"  Coordinates: {city['lat']:.4f}, {city['lon']:.4f}")
    print(f"  Population: {city.get('population', 'N/A')}")

