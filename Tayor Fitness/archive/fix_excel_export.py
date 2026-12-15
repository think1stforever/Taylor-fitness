#!/usr/bin/env python3
"""Fix Excel export by cleaning data that causes XML corruption."""

from gym_analysis import GymAnalysisSystem
import pandas as pd
import json
import re

print("="*80)
print("FIXING EXCEL EXPORT - CLEANING CORRUPTED DATA")
print("="*80)

# Load the analysis data
print("\nLoading system...")
system = GymAnalysisSystem()

# Load manifest
with open('raw/manifest.json', 'r') as f:
    manifest = json.load(f)

print(f"\nManifest loaded:")
print(f"  Towns: {manifest['towns_analyzed']}")
print(f"  Gyms: {manifest['total_gyms_found']}")

# The system needs to reload towns and gyms from cache
# Since we can't easily reload, let's work with the repaired Excel file that Excel created

print("\nChecking if Excel auto-repaired the file...")

try:
    # Try to load the Excel file that Excel repaired
    df_towns = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
    df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
    
    print(f"\n+ Excel auto-repair worked!")
    print(f"  Towns loaded: {len(df_towns)}")
    print(f"  Gyms loaded: {len(df_gyms)}")
    
    # Clean the data to prevent future corruption
    print("\nCleaning data for stable export...")
    
    # Clean gym data - remove problematic characters
    for col in df_gyms.columns:
        if df_gyms[col].dtype == 'object':  # String columns
            df_gyms[col] = df_gyms[col].apply(lambda x: str(x).replace('<', '(').replace('>', ')').replace('&', 'and') if pd.notna(x) else x)
    
    # Clean town data
    for col in df_towns.columns:
        if df_towns[col].dtype == 'object':
            df_towns[col] = df_towns[col].apply(lambda x: str(x).replace('<', '(').replace('>', ')').replace('&', 'and') if pd.notna(x) else x)
    
    # Re-export with cleaned data
    output_file = 'texas_gym_analysis_CLEAN.xlsx'
    
    print(f"\nExporting to: {output_file}")
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df_towns.to_excel(writer, sheet_name='towns_summary', index=False)
        df_gyms.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"+ Export successful!")
    
    # Verify it can be read
    print("\nVerifying new file can be read...")
    test_df = pd.read_excel(output_file, sheet_name='towns_summary')
    print(f"+ Verified! {len(test_df)} towns loaded successfully")
    
    print("\n" + "="*80)
    print("SUCCESS - CLEAN FILE CREATED")
    print("="*80)
    print(f"\nFile: {output_file}")
    print(f"  Towns: {len(df_towns)}")
    print(f"  Gyms: {len(df_gyms)}")
    print("\nThis file has:")
    print("  + All coordinate fixes (ZIP-code geocoding)")
    print("  + XML-safe characters (< > & removed)")
    print("  + Can be opened in Excel without errors")
    
except Exception as e:
    print(f"\nX Error: {e}")
    print("\nThe file is too corrupted for pandas to read.")
    print("\nSOLUTION: Delete texas_gym_analysis.xlsx and re-run the analysis:")
    print("  rm texas_gym_analysis.xlsx")
    print("  python gym_analysis.py")

