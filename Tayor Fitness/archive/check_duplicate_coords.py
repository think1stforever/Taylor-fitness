#!/usr/bin/env python3
"""Check for duplicate coordinates in projections file."""

import pandas as pd

print("="*80)
print("CHECKING FOR DUPLICATE COORDINATES")
print("="*80)

# Load data
df = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='towns_with_projections')

print(f"\nTotal cities: {len(df)}")

# Find duplicate coordinates
df['coord_key'] = df['lat'].round(4).astype(str) + '_' + df['lon'].round(4).astype(str)
duplicates = df[df.duplicated(subset=['coord_key'], keep=False)].sort_values('coord_key')

if len(duplicates) > 0:
    print(f"\nFound {len(duplicates)} cities with duplicate coordinates:")
    print(f"  {len(duplicates['coord_key'].unique())} unique coordinate pairs")
    
    for coord in duplicates['coord_key'].unique():
        cities = duplicates[duplicates['coord_key'] == coord]
        lat = cities.iloc[0]['lat']
        lon = cities.iloc[0]['lon']
        print(f"\n  Coordinates: {lat:.4f}, {lon:.4f}")
        for _, city in cities.iterrows():
            print(f"    - {city['town_name']}")
else:
    print("\n+ No duplicate coordinates found!")

print("\n" + "="*80)

