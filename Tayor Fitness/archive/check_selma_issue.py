#!/usr/bin/env python3
"""Check the Selma coordinate issue."""

import pandas as pd
import json

print("="*80)
print("CHECKING SELMA CITY COORDINATE ISSUE")
print("="*80)

# Load the coordinate fixes log
print("\nChecking coordinate fixes log...")
df_fixes = pd.read_csv('coordinate_fixes_log.csv')

selma = df_fixes[df_fixes['city'] == 'Selma city']
if len(selma) > 0:
    print("\nSelma city coordinate change:")
    print(f"  Old: {selma.iloc[0]['old_lat']:.4f}, {selma.iloc[0]['old_lon']:.4f}")
    print(f"  New: {selma.iloc[0]['new_lat']:.4f}, {selma.iloc[0]['new_lon']:.4f}")
    print(f"  Title: {selma.iloc[0]['title']}")
    print(f"  Query: {selma.iloc[0]['query']}")

# Load current data
print("\n" + "="*80)
print("CHECKING CURRENT DATA")
print("="*80)

df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
selma_current = df[df['town_name'] == 'Selma city']

if len(selma_current) > 0:
    print("\nSelma city in current data:")
    print(f"  Population: {int(selma_current.iloc[0]['population']):,}")
    print(f"  Coordinates: {selma_current.iloc[0]['lat']:.4f}, {selma_current.iloc[0]['lon']:.4f}")
    print(f"  FIPS: {selma_current.iloc[0]['census_fips']}")

# Check Census cache
print("\n" + "="*80)
print("CHECKING CENSUS CACHE")
print("="*80)

try:
    with open('raw/census_places_all_tx.json', 'r') as f:
        census_data = json.load(f)
    
    selma_census = [c for c in census_data if c['name'] == 'Selma city']
    if selma_census:
        for s in selma_census:
            print(f"\nSelma city in Census:")
            print(f"  Population: {s.get('population', 'N/A'):,}")
            print(f"  FIPS: {s.get('fips', 'N/A')}")
            print(f"  Cached coords: {s.get('city_hall_lat')}, {s.get('city_hall_lon')}")
except Exception as e:
    print(f"  Error loading census cache: {e}")

print("\n" + "="*80)
print("DIAGNOSIS")
print("="*80)
print("""
The issue is that HERE API found "Selman City" near Overton, TX instead of 
Selma near San Antonio.

Selma (correct, near San Antonio):
  - Population: ~11,000
  - FIPS: 66344
  - Coords: ~29.59, -98.31

Selman City (wrong):
  - Small community near Overton
  - Population: few hundred
  - Coords: ~32.19, -94.96

The geocoding query was too generic and picked the wrong city.
""")

print("\n" + "="*80)

