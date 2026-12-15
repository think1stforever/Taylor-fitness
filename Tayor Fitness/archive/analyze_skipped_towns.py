#!/usr/bin/env python3
"""Analyze why towns were skipped during analysis."""

import json

# Load census data
with open('raw/census_places_all_tx.json', 'r') as f:
    all_places = json.load(f)

# Load manifest to see which towns were analyzed
with open('raw/manifest.json', 'r') as f:
    manifest = json.load(f)

print(f"Total Texas places in population range: {len(all_places)}")
print(f"Towns successfully analyzed: {manifest['towns_analyzed']}")
print(f"Towns skipped: {len(all_places) - manifest['towns_analyzed']}")
print()

# Count reasons for skipping by checking geocoding cache
import os
from pathlib import Path

geocoding_dir = Path('raw/geocoding')
if geocoding_dir.exists():
    geocoded_count = len(list(geocoding_dir.glob('*.json')))
    print(f"Towns with cached geocoding: {geocoded_count}")
    print(f"Towns that failed geocoding: {len(all_places) - geocoded_count}")
else:
    print("No geocoding cache directory found")

# Check a sample of places that might have failed
print("\nFirst 20 place names from Census (to check if names are parseable):")
for i, place in enumerate(all_places[:20]):
    print(f"  {i+1}. {place['name']} (pop: {place['population']:,})")


