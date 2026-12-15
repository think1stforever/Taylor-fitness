#!/usr/bin/env python3
"""
Simple fix: Delete corrupted Excel and regenerate from cache.
Uses analyze_towns() which loads from cache (no new API calls if cache exists).
"""

import os

print("Deleting corrupted Excel file...")
if os.path.exists('texas_gym_analysis.xlsx'):
    os.remove('texas_gym_analysis.xlsx')
    print("+ Deleted")

print("\nRe-generating Excel from cached data...")
print("(This will use ALL cached data - no new API calls)\n")

from gym_analysis import GymAnalysisSystem

system = GymAnalysisSystem()

# analyze_towns() will load from cache since we have:
# - raw/census_places_all_tx.json (city list)
# - raw/cache/overpass/*.json (gym data for each city)
# - raw/cache/demographics/*.json (population data)
# - raw/cache/geocoding/*.json (coordinates)

system.analyze_towns()

print(f"\nData loaded:")
print(f"  Towns: {len(system.towns)}")
print(f"  Gyms: {len(system.gyms)}")

print("\nExporting to Excel with sanitization...")
system.export_to_excel()
system.save_manifest()

print("\n+ COMPLETE!")
print("File: texas_gym_analysis.xlsx")
print("\nThis used CACHED data only - no new API calls were made.")

