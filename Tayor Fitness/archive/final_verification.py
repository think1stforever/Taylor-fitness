#!/usr/bin/env python3
"""Final verification - force fresh load."""

import pandas as pd
import sys

print("="*80)
print("FINAL VERIFICATION - CHECKING IF FILES ARE CORRECT")
print("="*80)

# Force fresh load
df_cities = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary', engine='openpyxl')

print("\nChecking key cities:")
cities_to_check = ['Selma city', 'Little Elm city', 'Paloma Creek South CDP']

all_correct = True
for city_name in cities_to_check:
    city = df_cities[df_cities['town_name'] == city_name]
    if len(city) > 0:
        city = city.iloc[0]
        lat, lon = city['lat'], city['lon']
        
        # Expected coordinates
        expected = {
            'Selma city': (29.5865, -98.3153, 'San Antonio'),
            'Little Elm city': (33.1925, -96.9200, 'DFW North'),
            'Paloma Creek South CDP': (33.2100, -96.9327, 'DFW North')
        }
        
        exp_lat, exp_lon, exp_location = expected[city_name]
        
        # Check if within 0.01 degrees (about 0.7 miles)
        lat_match = abs(lat - exp_lat) < 0.01
        lon_match = abs(lon - exp_lon) < 0.01
        
        if lat_match and lon_match:
            print(f"  + {city_name}: {lat:.4f}, {lon:.4f} ({exp_location}) - CORRECT")
        else:
            print(f"  X {city_name}: {lat:.4f}, {lon:.4f}")
            print(f"      Expected: {exp_lat:.4f}, {exp_lon:.4f} ({exp_location})")
            all_correct = False

print("\n" + "="*80)
if all_correct:
    print("++ ALL COORDINATES VERIFIED CORRECT!")
    print("   Ready for final comprehensive verification.")
else:
    print("XX COORDINATES STILL WRONG!")
    print("   The Excel file may be locked or cached.")
print("="*80)

sys.exit(0 if all_correct else 1)

