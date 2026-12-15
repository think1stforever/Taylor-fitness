#!/usr/bin/env python3
"""Add investment insights sheets to the Excel file."""

import pandas as pd
import numpy as np

print("="*80)
print("ADDING INVESTMENT INSIGHTS TO EXCEL FILE")
print("="*80)

# Load existing data
print("\nLoading base analysis...")
df_base = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
print(f"  Loaded {len(df_base)} cities")

print("\nLoading projections...")
df_proj = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='projections_only')
df_cohorts = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='cohort_statistics')
df_towns_proj = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='towns_with_projections')
print(f"  Loaded projection sheets")

# Merge projections with base data
print("\nMerging data...")
df_full = df_base.merge(
    df_proj[['city_name', 'pop_2027_projected', 'pop_2032_projected']],
    left_on='town_name',
    right_on='city_name',
    how='left'
)
df_full = df_full.drop(columns=['city_name'], errors='ignore')

# Calculate people per gym
df_full['people_per_gym'] = df_full.apply(
    lambda x: x['population'] / x['num_all_gyms'] if x['num_all_gyms'] > 0 else np.inf,
    axis=1
)

# ============================================================================
# SHEET 1: TOP 25 UNDERSERVED MARKETS
# ============================================================================

print("\nCreating Top 25 Underserved Markets sheet...")

underserved = df_full[
    (df_full['population'] >= 5000) & 
    (df_full['num_all_gyms'] > 0)
].nlargest(25, 'people_per_gym')[['town_name', 'population', 'num_all_gyms', 'people_per_gym', 
                                    'straight_line_miles_to_coast', 'growth_rate_10yr', 
                                    'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 
                                    'gyms_within_20mi', 'lat', 'lon']].copy()

underserved['rank'] = range(1, len(underserved) + 1)
underserved = underserved[['rank', 'town_name', 'population', 'num_all_gyms', 'people_per_gym',
                           'growth_rate_10yr', 'straight_line_miles_to_coast',
                           'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 'gyms_within_20mi',
                           'lat', 'lon']]

# Rename columns for clarity
underserved.columns = ['Rank', 'City', 'Population', 'Total_Gyms', 'People_Per_Gym',
                       'Growth_Rate_10yr_%', 'Miles_From_Coast',
                       'Gyms_Within_3mi', 'Gyms_Within_5mi', 'Gyms_Within_10mi', 'Gyms_Within_20mi',
                       'Latitude', 'Longitude']

print(f"  Created with {len(underserved)} cities")

# ============================================================================
# SHEET 2: TOP 25 FASTEST GROWING CITIES
# ============================================================================

print("Creating Top 25 Fastest Growing Cities sheet...")

fastest_growing = df_full[
    df_full['growth_rate_10yr'].notna()
].nlargest(25, 'growth_rate_10yr')[['town_name', 'population_2010', 'population_2020', 
                                      'growth_rate_10yr', 'num_all_gyms', 'people_per_gym',
                                      'straight_line_miles_to_coast', 'pop_2027_projected',
                                      'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi',
                                      'gyms_within_20mi', 'lat', 'lon']].copy()

fastest_growing['rank'] = range(1, len(fastest_growing) + 1)
fastest_growing = fastest_growing[['rank', 'town_name', 'population_2010', 'population_2020',
                                    'growth_rate_10yr', 'pop_2027_projected', 'num_all_gyms', 'people_per_gym',
                                    'straight_line_miles_to_coast',
                                    'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 'gyms_within_20mi',
                                    'lat', 'lon']]

# Rename columns
fastest_growing.columns = ['Rank', 'City', 'Pop_2010', 'Pop_2020', 'Growth_Rate_10yr_%', 
                           'Pop_2027_Projected', 'Total_Gyms', 'People_Per_Gym',
                           'Miles_From_Coast',
                           'Gyms_Within_3mi', 'Gyms_Within_5mi', 'Gyms_Within_10mi', 'Gyms_Within_20mi',
                           'Latitude', 'Longitude']

print(f"  Created with {len(fastest_growing)} cities")

# ============================================================================
# SHEET 3: TOP 25 INVESTMENT OPPORTUNITIES
# ============================================================================

print("Creating Top 25 Investment Opportunities sheet...")

# Calculate investment score
df_scored = df_full[
    (df_full['num_all_gyms'] > 0) & 
    (df_full['growth_rate_10yr'].notna()) & 
    (df_full['population'] >= 5000)
].copy()

# Normalize metrics to 0-100 scale
df_scored['growth_score'] = (
    (df_scored['growth_rate_10yr'] - df_scored['growth_rate_10yr'].min()) / 
    (df_scored['growth_rate_10yr'].max() - df_scored['growth_rate_10yr'].min()) * 100
)
df_scored['underserved_score'] = (
    (df_scored['people_per_gym'] - df_scored['people_per_gym'].min()) / 
    (df_scored['people_per_gym'].max() - df_scored['people_per_gym'].min()) * 100
)
df_scored['population_score'] = (
    (df_scored['population'] - df_scored['population'].min()) / 
    (df_scored['population'].max() - df_scored['population'].min()) * 100
)

# Combined score: 40% underserved, 30% growth, 30% population
df_scored['investment_score'] = (
    df_scored['underserved_score'] * 0.4 +
    df_scored['growth_score'] * 0.3 +
    df_scored['population_score'] * 0.3
)

top_investments = df_scored.nlargest(25, 'investment_score')[
    ['town_name', 'population', 'growth_rate_10yr', 'num_all_gyms', 'people_per_gym',
     'investment_score', 'pop_2027_projected', 'straight_line_miles_to_coast',
     'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 'gyms_within_20mi',
     'lat', 'lon']
].copy()

top_investments['rank'] = range(1, len(top_investments) + 1)
top_investments = top_investments[['rank', 'town_name', 'population', 'growth_rate_10yr',
                                    'num_all_gyms', 'people_per_gym', 'investment_score',
                                    'pop_2027_projected', 'straight_line_miles_to_coast',
                                    'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 
                                    'gyms_within_20mi', 'lat', 'lon']]

# Rename columns
top_investments.columns = ['Rank', 'City', 'Population_2020', 'Growth_Rate_10yr_%',
                           'Total_Gyms', 'People_Per_Gym', 'Investment_Score',
                           'Pop_2027_Projected', 'Miles_From_Coast',
                           'Gyms_Within_3mi', 'Gyms_Within_5mi', 'Gyms_Within_10mi', 'Gyms_Within_20mi',
                           'Latitude', 'Longitude']

print(f"  Created with {len(top_investments)} cities")

# ============================================================================
# SAVE TO EXCEL
# ============================================================================

print("\nSaving to Excel with all sheets...")

output_file = 'texas_gym_analysis_with_projections.xlsx'

# Try to write, if file is locked, save to temp file
try:
    with pd.ExcelWriter(output_file, engine='openpyxl', mode='w') as writer:
        # Original sheets
        df_towns_proj.to_excel(writer, sheet_name='towns_with_projections', index=False)
        df_proj.to_excel(writer, sheet_name='projections_only', index=False)
        df_cohorts.to_excel(writer, sheet_name='cohort_statistics', index=False)
        
        # New insights sheets
        underserved.to_excel(writer, sheet_name='TOP_25_Underserved', index=False)
        fastest_growing.to_excel(writer, sheet_name='TOP_25_Fastest_Growing', index=False)
        top_investments.to_excel(writer, sheet_name='TOP_25_Best_Opportunities', index=False)
    print(f"+ Saved to: {output_file}")
except PermissionError:
    print(f"\nWARNING: {output_file} is locked (probably open in Excel)")
    print("Saving to temporary file: texas_gym_analysis_with_projections_UPDATED.xlsx")
    output_file = 'texas_gym_analysis_with_projections_UPDATED.xlsx'
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # Original sheets
        df_towns_proj.to_excel(writer, sheet_name='towns_with_projections', index=False)
        df_proj.to_excel(writer, sheet_name='projections_only', index=False)
        df_cohorts.to_excel(writer, sheet_name='cohort_statistics', index=False)
        
        # New insights sheets
        underserved.to_excel(writer, sheet_name='TOP_25_Underserved', index=False)
        fastest_growing.to_excel(writer, sheet_name='TOP_25_Fastest_Growing', index=False)
        top_investments.to_excel(writer, sheet_name='TOP_25_Best_Opportunities', index=False)
    print(f"+ Saved to: {output_file}")
    print("  Please close the original file and manually replace it with this updated version.")

print("\n" + "="*80)
print("SHEETS IN FILE")
print("="*80)
print("""
1. towns_with_projections   - All cities with full data
2. projections_only         - Just projection columns
3. cohort_statistics        - Peer cohort analysis
4. TOP_25_Underserved       - ** NEW ** Highest people/gym ratio
5. TOP_25_Fastest_Growing   - ** NEW ** Highest growth 2010-2020
6. TOP_25_Best_Opportunities - ** NEW ** Combined investment score
""")

print("\n" + "="*80)
print("KEY INSIGHTS PREVIEW")
print("="*80)

print("\nTop 3 Underserved Markets:")
for i, (_, city) in enumerate(underserved.head(3).iterrows(), 1):
    print(f"  {i}. {city['City']}: {int(city['People_Per_Gym']):,} people/gym")

print("\nTop 3 Fastest Growing:")
for i, (_, city) in enumerate(fastest_growing.head(3).iterrows(), 1):
    print(f"  {i}. {city['City']}: {city['Growth_Rate_10yr_%']:+.1f}% growth")

print("\nTop 3 Investment Opportunities:")
for i, (_, city) in enumerate(top_investments.head(3).iterrows(), 1):
    print(f"  {i}. {city['City']}: Score {city['Investment_Score']:.1f}")

print("\n" + "="*80)
print("COMPLETE!")
print("="*80)
print("\nFile: texas_gym_analysis_with_projections.xlsx")
print("Now includes 6 sheets with all insights and rankings!")
print("="*80)
