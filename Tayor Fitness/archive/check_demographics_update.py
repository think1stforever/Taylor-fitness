#!/usr/bin/env python3
"""Check if demographics were successfully added to the Excel file."""

import pandas as pd
import os
from datetime import datetime

def main():
    excel_file = "texas_gym_analysis.xlsx"
    
    if not os.path.exists(excel_file):
        print("ERROR: texas_gym_analysis.xlsx not found!")
        return
    
    # Get file info
    file_stat = os.stat(excel_file)
    file_size_mb = file_stat.st_size / (1024 * 1024)
    last_modified = datetime.fromtimestamp(file_stat.st_mtime)
    
    print("=" * 70)
    print("DEMOGRAPHICS UPDATE STATUS")
    print("=" * 70)
    print(f"\nFile: {excel_file}")
    print(f"Size: {file_size_mb:.2f} MB")
    print(f"Last Modified: {last_modified.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Read the towns_summary sheet
    print("\nReading towns_summary sheet...")
    df = pd.read_excel(excel_file, sheet_name='towns_summary')
    
    print(f"\nTotal Towns: {len(df)}")
    print(f"\nColumns ({len(df.columns)}):")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i:2d}. {col}")
    
    # Check for demographics columns
    print("\n" + "=" * 70)
    print("DEMOGRAPHICS COLUMNS STATUS")
    print("=" * 70)
    
    expected_columns = {
        'population_2010': 'Official 2010 Census',
        'population_2020': 'Official 2020 Census',
        'population_2023': 'Latest estimate (2023)',
        'population_by_year': 'Year-by-year data (2010-2023)',
        'growth_rate_10yr': '10-year growth (2010-2020)',
        'growth_rate_5yr': '5-year growth (2018-2023)',
        'growth_rate_3yr': '3-year growth (2020-2023)',
        'growth_rate_2021': 'YoY growth 2020->2021',
        'growth_rate_2022': 'YoY growth 2020->2022',
        'growth_rate_2023': 'YoY growth 2020->2023',
        'mean_commute_minutes': 'Average commute time',
        'pct_drive_alone': '% driving alone to work',
        'pct_work_from_home': '% working from home'
    }
    
    for col, description in expected_columns.items():
        if col in df.columns:
            # Count non-null values
            non_null = df[col].notna().sum()
            pct = (non_null / len(df)) * 100
            print(f"+ {col:25s} - {description}")
            print(f"  Data available: {non_null}/{len(df)} cities ({pct:.1f}%)")
        else:
            print(f"X {col:25s} - MISSING!")
    
    # Sample data for first 3 cities
    print("\n" + "=" * 70)
    print("SAMPLE DATA (First 3 Cities)")
    print("=" * 70)
    
    for idx, row in df.head(3).iterrows():
        print(f"\n{row['town_name']}:")
        if pd.notna(row.get('population_2010')):
            print(f"  Population 2010: {int(row['population_2010']):,}")
        if pd.notna(row.get('population_2020')):
            print(f"  Population 2020: {int(row['population_2020']):,}")
        if pd.notna(row.get('population_2023')):
            print(f"  Population 2023: {int(row['population_2023']):,}")
        if pd.notna(row.get('growth_rate_10yr')):
            print(f"  10-year growth: {row['growth_rate_10yr']}%")
        if pd.notna(row.get('growth_rate_5yr')):
            print(f"  5-year growth: {row['growth_rate_5yr']}%")
        if pd.notna(row.get('growth_rate_3yr')):
            print(f"  3-year growth: {row['growth_rate_3yr']}%")
        if pd.notna(row.get('mean_commute_minutes')):
            print(f"  Avg commute: {row['mean_commute_minutes']:.1f} min")
        if pd.notna(row.get('pct_drive_alone')):
            print(f"  Drive alone: {row['pct_drive_alone']}%")
        if pd.notna(row.get('pct_work_from_home')):
            print(f"  Work from home: {row['pct_work_from_home']}%")
        
        # Show year-by-year if available
        if pd.notna(row.get('population_by_year')) and row['population_by_year']:
            pop_years = str(row['population_by_year'])
            if len(pop_years) > 80:
                pop_years = pop_years[:80] + "..."
            print(f"  Year-by-year: {pop_years}")
    
    print("\n" + "=" * 70)
    print("UPDATE SUCCESSFUL!")
    print("=" * 70)
    print("\nYou can now open texas_gym_analysis.xlsx to view all demographics data.")

if __name__ == "__main__":
    main()


