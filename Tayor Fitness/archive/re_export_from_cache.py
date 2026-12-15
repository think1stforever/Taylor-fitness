#!/usr/bin/env python3
"""Re-export Excel file from cached data if the original export is corrupted."""

import sys
import os

# Make sure we're in the right directory
os.chdir('Tayor Fitness' if not os.path.exists('gym_analysis.py') else '.')

from gym_analysis import GymAnalysisSystem

print("="*80)
print("RE-EXPORTING FROM CACHE DATA")
print("="*80)

print("\nInitializing system...")
system = GymAnalysisSystem()

# Load manifest to verify data exists
import json

if os.path.exists('raw/manifest.json'):
    with open('raw/manifest.json', 'r') as f:
        manifest = json.load(f)
    
    print(f"\nManifest found:")
    print(f"  Timestamp: {manifest.get('timestamp', 'N/A')}")
    print(f"  Towns analyzed: {manifest.get('towns_analyzed', 'N/A')}")
    print(f"  Total gyms: {manifest.get('total_gyms_found', 'N/A')}")
    print(f"  API calls: {manifest.get('api_calls_used', 'N/A')}")
else:
    print("\nWARNING: No manifest found. Attempting to load from class state...")

# The system should have towns and gyms data
# We need to re-run analyze_towns() or load from cache

print("\nAttempting to re-export...")

try:
    # Try direct export if data is already loaded
    if hasattr(system, 'towns') and len(system.towns) > 0:
        print(f"Found {len(system.towns)} towns in memory")
        print(f"Found {len(system.gyms)} gyms in memory")
    else:
        print("No data in memory - cannot re-export without re-running analysis")
        print("\nThe Excel file texas_gym_analysis.xlsx exists but may be locked.")
        print("Try:")
        print("  1. Close Excel if you have the file open")
        print("  2. Wait a few seconds")
        print("  3. Try opening texas_gym_analysis.xlsx again")
        sys.exit(1)
    
    # Export
    system.export_to_excel('texas_gym_analysis_REEXPORT.xlsx')
    
    print("\n+ Re-export successful!")
    print("File saved as: texas_gym_analysis_REEXPORT.xlsx")
    
except Exception as e:
    print(f"\nX Error during re-export: {e}")
    print("\nThe original texas_gym_analysis.xlsx file exists.")
    print("If you're having trouble opening it:")
    print("  1. Make sure Excel isn't already open with the file")
    print("  2. Try copying it to a new name")
    print("  3. Check file permissions")


