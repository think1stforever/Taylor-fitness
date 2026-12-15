#!/usr/bin/env python3
"""
Re-export Excel file with updated demographics columns.
This script re-processes cached data to add demographics without re-fetching gyms.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from gym_analysis import GymAnalysisSystem

def main():
    print("=" * 70)
    print("RE-EXPORTING EXCEL WITH DEMOGRAPHICS")
    print("=" * 70)
    print("\nThis will:")
    print("1. Re-fetch demographics from cache (or Census API if not cached)")
    print("2. Update the Excel file with new columns:")
    print("   - population_by_year (year-by-year estimates)")
    print("   - growth_rate_2021, growth_rate_2022, growth_rate_2023")
    print("3. Keep all existing gym data unchanged")
    print("\n" + "=" * 70)
    
    # Initialize system
    system = GymAnalysisSystem()
    
    # Load existing towns from cache
    print("\nLoading existing town data from cache...")
    import json
    from pathlib import Path
    
    manifest_path = Path("raw/manifest.json")
    if not manifest_path.exists():
        print("ERROR: No manifest.json found. You need to run the full analysis first.")
        print("Run: python gym_analysis.py")
        return
    
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
    
    print(f"Last analysis: {manifest.get('timestamp', 'unknown')}")
    print(f"Towns analyzed: {manifest.get('towns_analyzed', 0)}")
    print(f"Gyms found: {manifest.get('total_gyms_found', 0)}")
    
    # Re-run analysis (will use cache for everything)
    print("\nRe-processing with cached data...")
    print("(This will use cached gym data and re-fetch demographics)")
    system.analyze_towns()
    
    # Export updated Excel
    system.export_to_excel()
    
    # Save manifest
    system.save_manifest()
    
    print("\n" + "=" * 70)
    print("+ EXPORT COMPLETE!")
    print("=" * 70)
    print("\nNew columns added to towns_summary sheet:")
    print("  - population_by_year (all years 2010-2023)")
    print("  - growth_rate_2021, growth_rate_2022, growth_rate_2023")
    print("  - Updated order: 10yr, 5yr, 3yr growth rates")
    print("\nCheck 'texas_gym_analysis.xlsx' for updated results!")

if __name__ == "__main__":
    main()

