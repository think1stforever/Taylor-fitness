#!/usr/bin/env python3
"""Check the Census Gazetteer file format."""

import requests

url = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2023_Gazetteer/2023_gaz_place_48.txt"

response = requests.get(url, timeout=30)
lines = response.text.strip().split('\n')

print("First 5 lines of Gazetteer file:")
for i, line in enumerate(lines[:5]):
    print(f"\nLine {i}:")
    parts = line.split('\t')
    for j, part in enumerate(parts):
        print(f"  Column {j}: {part}")

print("\n\nLooking for Selma...")
for line in lines:
    if 'Selma' in line and 'city' in line:
        print(f"\nFound Selma:")
        parts = line.split('\t')
        for j, part in enumerate(parts):
            print(f"  Column {j}: {part}")
        break

