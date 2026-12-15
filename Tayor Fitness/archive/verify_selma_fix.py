#!/usr/bin/env python3
"""Verify Selma and other cities have correct coordinates now."""

import pandas as pd

df = pd.read_excel('texas_gym_analysis_CENSUS_FIXED.xlsx', sheet_name='towns_summary')

cities_to_check = ['Selma city', 'Baytown city', 'Buda city', 'Spring CDP', 'Little Elm city']

print("Verifying fixed coordinates:\n")
for city_name in cities_to_check:
    city = df[df['town_name'] == city_name]
    if len(city) > 0:
        city = city.iloc[0]
        print(f"{city_name}:")
        print(f"  Population: {int(city['population']):,}")
        print(f"  Coordinates: {city['lat']:.4f}, {city['lon']:.4f}")
        
        # Verify location makes sense
        lat, lon = city['lat'], city['lon']
        location = ""
        if 29.2 <= lat <= 29.9 and -98.9 <= lon <= -98.0:
            location = "San Antonio area"
        elif 29.5 <= lat <= 30.2 and -95.8 <= lon <= -94.5:
            location = "Houston area"
        elif 30.0 <= lat <= 30.5 and -98.0 <= lon <= -97.5:
            location = "Austin area"
        elif 32.7 <= lat <= 33.3 and -97.3 <= lon <= -96.5:
            location = "DFW area"
        else:
            location = "Other Texas location"
        
        print(f"  Location: {location}")
        
        if city_name == "Selma city" and "San Antonio" in location:
            print("  + CORRECT!")
        elif city_name == "Baytown city" and "Houston" in location:
            print("  + CORRECT!")
        elif city_name == "Buda city" and "Austin" in location:
            print("  + CORRECT!")
        elif city_name == "Spring CDP" and "Houston" in location:
            print("  + CORRECT!")
        elif city_name == "Little Elm city" and "DFW" in location:
            print("  + CORRECT!")
        
        print()

