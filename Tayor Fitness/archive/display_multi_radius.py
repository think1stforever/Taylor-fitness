#!/usr/bin/env python3
"""
Display multi-radius results from Texas Gym Analysis
"""

import pandas as pd


def display_multi_radius_results():
    """Display the multi-radius analysis results."""
    print("Texas Gym Investment Analysis - Multi-Radius Results")
    print("=" * 80)
    
    try:
        # Load the Excel file
        towns_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
        gyms_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
        
        print(f"\nOVERVIEW:")
        print(f"Towns Analyzed: {len(towns_df)}")
        print(f"Total Gyms in Database: {len(gyms_df)}")
        
        print(f"\nMULTI-RADIUS ANALYSIS (From City Hall):")
        print("=" * 80)
        print(f"{'Town':<15} {'Pop':<10} {'3mi':<6} {'5mi':<6} {'10mi':<7} {'20mi':<7} {'Coast(min)':<12}")
        print("-" * 80)
        
        for _, row in towns_df.iterrows():
            print(f"{row['town_name']:<15} {row['population']:<10,} "
                  f"{row['gyms_within_3mi']:<6} "
                  f"{row['gyms_within_5mi']:<6} "
                  f"{row['gyms_within_10mi']:<7} "
                  f"{row['gyms_within_20mi']:<7} "
                  f"{row['drive_minutes_to_coast']:<12}")
        
        print(f"\nLUBBOCK DETAILED ANALYSIS:")
        print("-" * 80)
        lubbock = towns_df[towns_df['town_name'] == 'Lubbock']
        if not lubbock.empty:
            lbb = lubbock.iloc[0]
            print(f"Within 3 miles of City Hall:  {lbb['gyms_within_3mi']} gyms")
            print(f"Within 5 miles of City Hall:  {lbb['gyms_within_5mi']} gyms")
            print(f"Within 10 miles of City Hall: {lbb['gyms_within_10mi']} gyms")
            print(f"Within 20 miles of City Hall: {lbb['gyms_within_20mi']} gyms")
            
            # Show Lubbock gyms
            print(f"\nLubbock Gyms Found:")
            lubbock_gyms = gyms_df[gyms_df['town_name'] == 'Lubbock']
            if not lubbock_gyms.empty:
                for idx, gym in lubbock_gyms.iterrows():
                    print(f"  - {gym['gym_name']} ({gym['lat']:.4f}, {gym['lon']:.4f})")
            else:
                print("  No gyms in detailed listing")
        
        print(f"\nKEY FINDINGS:")
        print("-" * 80)
        print("+ Multi-radius analysis shows gym density at different distances")
        print("+ City Hall used as center point for more accurate measurements")
        print("+ Verification disabled for faster processing")
        print("+ Reduced API batches from 7 to 3 per city")
        
    except Exception as e:
        print(f"Error reading results: {e}")


if __name__ == "__main__":
    display_multi_radius_results()

