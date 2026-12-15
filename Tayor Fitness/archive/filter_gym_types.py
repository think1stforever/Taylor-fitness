#!/usr/bin/env python3
"""
Filter gym types from existing data (no API calls)
Remove CrossFit and personal training gyms based on name patterns
"""

import pandas as pd
import json


def filter_gym_types(input_file='texas_gym_analysis.xlsx', output_file='texas_gym_analysis_filtered.xlsx'):
    """Filter out CrossFit and personal training gyms from existing data."""
    
    print("Filtering gym types from existing data...")
    print("=" * 70)
    
    # Read the existing Excel file
    gyms_df = pd.read_excel(input_file, sheet_name='gyms')
    towns_df = pd.read_excel(input_file, sheet_name='towns_summary')
    
    print(f"Original gym count: {len(gyms_df)}")
    
    # Keywords to filter OUT (exclude these)
    exclude_keywords = [
        'crossfit', 'cross fit', 'cf ', 'cf-', 'xfit',
        'personal training', 'personal trainer', 'pt ', 'pt-',
        'private training', 'private trainer'
    ]
    
    # Create filter mask - start with all False
    exclude_mask = pd.Series([False] * len(gyms_df), index=gyms_df.index)
    
    for keyword in exclude_keywords:
        # Case-insensitive search in gym name
        mask = gyms_df['gym_name'].str.contains(keyword, case=False, na=False)
        exclude_mask = exclude_mask | mask  # OR operation to combine matches
        if mask.sum() > 0:
            print(f"  Filtering out '{keyword}': {mask.sum()} gyms")
    
    # Keep gyms that DON'T match exclude patterns
    filtered_gyms = gyms_df[~exclude_mask].copy()
    
    print(f"\nFiltered gym count: {len(filtered_gyms)}")
    print(f"Gyms removed: {len(gyms_df) - len(filtered_gyms)}")
    
    # Update town gym counts based on filtered data
    for idx, town_row in towns_df.iterrows():
        town_name = town_row['town_name']
        
        # Count filtered gyms at different radii
        town_gyms = filtered_gyms[filtered_gyms['town_name'] == town_name]
        
        if len(town_gyms) > 0:
            # Calculate distances (would need lat/lon from towns_df)
            # For now, just update total count
            towns_df.at[idx, 'num_all_gyms'] = len(town_gyms)
            towns_df.at[idx, 'gym_bucket'] = f"{len(town_gyms)} gyms"
    
    # Save filtered results
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        towns_df.to_excel(writer, sheet_name='towns_summary', index=False)
        filtered_gyms.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"\nFiltered data saved to: {output_file}")
    
    # Show sample of removed gyms
    removed_gyms = gyms_df[exclude_mask]
    if len(removed_gyms) > 0:
        print(f"\nSample of removed gyms:")
        for _, gym in removed_gyms.head(10).iterrows():
            print(f"  - {gym['gym_name']} ({gym['town_name']})")
    
    return filtered_gyms, towns_df


if __name__ == "__main__":
    print("=" * 70)
    print("Gym Type Filtering Tool")
    print("=" * 70)
    print("\nThis filters existing data without calling APIs.")
    print("Removes: CrossFit, Personal Training gyms\n")
    
    filtered_gyms, filtered_towns = filter_gym_types()
    
    print("\n" + "=" * 70)
    print("Filtering complete!")
    print("=" * 70)

