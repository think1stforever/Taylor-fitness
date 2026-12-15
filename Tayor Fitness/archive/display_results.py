#!/usr/bin/env python3
"""
Display results from the Texas Gym Analysis
"""

import pandas as pd
import json


def display_results():
    """Display the analysis results in a readable format."""
    print("Texas Gym Investment Analysis - Updated Results")
    print("=" * 60)
    
    try:
        # Load the Excel file
        towns_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
        gyms_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
        
        print(f"\nOVERVIEW:")
        print(f"Towns Analyzed: {len(towns_df)}")
        print(f"Total Gyms Found: {len(gyms_df)}")
        print(f"Towns Excluded (too close to coast): 1 (Houston)")
        
        print(f"\nTOWN SUMMARY:")
        print("-" * 60)
        print(f"{'Town':<15} {'Population':<12} {'Gyms Found':<12} {'Coast (min)':<12}")
        print("-" * 60)
        
        for _, row in towns_df.iterrows():
            print(f"{row['town_name']:<15} {row['population']:<12,} {row['num_all_gyms']:<12} {row['drive_minutes_to_coast']:<12}")
        
        print(f"\nGYM VERIFICATION SUMMARY:")
        print("-" * 60)
        verified_count = gyms_df['verification_verified'].sum()
        total_gyms = len(gyms_df)
        verification_rate = (verified_count / total_gyms * 100) if total_gyms > 0 else 0
        
        print(f"Verified Gyms: {verified_count}/{total_gyms} ({verification_rate:.1f}%)")
        print(f"Average Confidence Score: {gyms_df['verification_confidence_score'].mean():.2f}")
        print(f"Average Sources Checked: {gyms_df['verification_sources_checked'].mean():.1f}")
        
        print(f"\nSAMPLE GYM DATA (First 10 gyms):")
        print("-" * 80)
        sample_gyms = gyms_df.head(10)
        for _, gym in sample_gyms.iterrows():
            print(f"Name: {gym['gym_name']}")
            print(f"  Address: {gym['address']}")
            print(f"  Location: {gym['lat']:.4f}, {gym['lon']:.4f}")
            print(f"  Verified: {gym['verification_verified']}")
            print(f"  Confidence: {gym['verification_confidence_score']:.2f}")
            print(f"  Sources: {gym['verification_sources_checked']}")
            print()
        
        print(f"\nKEY CHANGES IMPLEMENTED:")
        print("-" * 60)
        print("+ Removed deduplication from gym density analysis")
        print("+ Added address-based deduplication for gym listings")
        print("+ Implemented cross-reference verification (3 sources)")
        print("+ Removed investment ranking/rating features")
        print("+ Added verification data to Excel output")
        
        print(f"\nVERIFICATION SOURCES USED:")
        print("-" * 60)
        print("1. OpenStreetMap Nominatim (reverse geocoding)")
        print("2. Address validation with coordinates")
        print("3. Name consistency across data fields")
        
        # Show verification notes for a few gyms
        print(f"\nSAMPLE VERIFICATION NOTES:")
        print("-" * 60)
        for i, gym in sample_gyms.iterrows():
            if gym['verification_notes']:
                print(f"{gym['gym_name']}: {gym['verification_notes']}")
        
    except Exception as e:
        print(f"Error reading results: {e}")


if __name__ == "__main__":
    display_results()
