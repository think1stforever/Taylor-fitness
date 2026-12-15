#!/usr/bin/env python3
"""Update demographics data for all cities using ACS 1-Year estimates."""

import json
import os
import pandas as pd
from gym_analysis import GymAnalysisSystem

def main():
    print("="*70)
    print("UPDATING DEMOGRAPHICS DATA WITH ACS 1-YEAR ESTIMATES")
    print("="*70)
    
    system = GymAnalysisSystem()
    
    # Load existing towns from Excel file
    excel_file = "texas_gym_analysis.xlsx"
    if not os.path.exists(excel_file):
        print("\nERROR: No existing analysis found. Please run gym_analysis.py first.")
        return
    
    print(f"\nReading towns from {excel_file}...")
    df = pd.read_excel(excel_file, sheet_name='towns_summary')
    
    towns = []
    for _, row in df.iterrows():
        # Extract FIPS from census_fips column (format: "4801234")
        fips_str = str(row.get('census_fips', ''))
        if fips_str and len(fips_str) >= 5:
            # Remove state prefix (48) to get place FIPS
            place_fips = fips_str[2:]  # Skip first 2 digits (state code)
            towns.append({
                'name': row.get('town_name', 'Unknown'),
                'fips': place_fips
            })
    
    print(f"Found {len(towns)} towns to update demographics for")
    
    # Clear existing demographics cache to force re-fetch
    demographics_dir = "raw/cache/demographics"
    if os.path.exists(demographics_dir):
        print("\nClearing old demographics cache...")
        for filename in os.listdir(demographics_dir):
            if filename.startswith('demographics_') and filename.endswith('.json'):
                file_path = os.path.join(demographics_dir, filename)
                try:
                    os.remove(file_path)
                    print(f"  Removed: {filename}")
                except Exception as e:
                    print(f"  Error removing {filename}: {e}")
    
    print("\n" + "="*70)
    print("FETCHING NEW DEMOGRAPHICS DATA")
    print("="*70)
    
    success_count = 0
    partial_count = 0
    fail_count = 0
    
    for i, town in enumerate(towns, 1):
        town_name = town.get('name', 'Unknown')
        town_fips = town.get('fips', '')
        
        if not town_fips or len(town_fips) < 4:
            print(f"\n[{i}/{len(towns)}] {town_name}: Invalid FIPS code - SKIP")
            fail_count += 1
            continue
        
        print(f"\n[{i}/{len(towns)}] {town_name} (FIPS: {town_fips})")
        
        # Fetch demographics
        demographics = system.get_population_demographics(town_fips, town_name)
        
        # Check what we got
        has_2021 = demographics.get('population_by_year', {}).get(2021) is not None
        has_2022 = demographics.get('population_by_year', {}).get(2022) is not None
        has_2023 = demographics.get('population_2023') is not None
        
        if has_2021 and has_2022:
            print(f"  + SUCCESS: Retrieved 2021, 2022, 2023 estimates")
            print(f"    2020: {demographics.get('population_2020', 'N/A'):,}")
            if has_2021:
                print(f"    2021: {demographics['population_by_year'][2021]:,}")
            if has_2022:
                print(f"    2022: {demographics['population_by_year'][2022]:,}")
            if has_2023:
                print(f"    2023: {demographics['population_2023']:,}")
            success_count += 1
        elif has_2021 or has_2022 or has_2023:
            print(f"  ~ PARTIAL: Some years retrieved")
            partial_count += 1
        else:
            print(f"  X FAILED: No new estimates retrieved")
            fail_count += 1
    
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Total cities: {len(towns)}")
    print(f"  + Success (2021+2022): {success_count}")
    print(f"  ~ Partial (some years): {partial_count}")
    print(f"  X Failed (no data): {fail_count}")
    
    print("\n" + "="*70)
    print("NEXT STEP")
    print("="*70)
    print("Run: python re_export_with_demographics.py")
    print("This will re-export the Excel file with updated demographics.")

if __name__ == "__main__":
    main()

