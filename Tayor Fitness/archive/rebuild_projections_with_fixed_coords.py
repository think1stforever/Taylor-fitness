#!/usr/bin/env python3
"""Rebuild projections file with fixed coordinates and add insights sheets."""

import pandas as pd
import numpy as np

print("="*80)
print("REBUILDING PROJECTIONS FILE WITH FIXED COORDINATES")
print("="*80)

# Load fixed coordinates
print("\nLoading fixed coordinates...")
df_fixed = pd.read_excel('texas_gym_analysis_FIXED_COORDS.xlsx', sheet_name='towns_summary')
print(f"  Loaded {len(df_fixed)} cities with fixed coordinates")

# Load old projections data
print("\nLoading old projections data...")
df_proj = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='projections_only')
df_cohorts = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='cohort_statistics')
print(f"  Loaded {len(df_proj)} projections")

# Merge fixed coordinates with projections
print("\nMerging data...")
# Get available projection columns
proj_cols = ['city_name']
for col in ['pop_2027_projected', 'pop_2032_projected', 'pop_2035_projected']:
    if col in df_proj.columns:
        proj_cols.append(col)

df_full = df_fixed.merge(
    df_proj[proj_cols],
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
# CREATE INSIGHTS SHEETS
# ============================================================================

print("\nCreating insights sheets...")

# SHEET 1: TOP 25 UNDERSERVED
underserved = df_full[
    (df_full['population'] >= 5000) & 
    (df_full['num_all_gyms'] > 0)
].nlargest(25, 'people_per_gym')[
    ['town_name', 'population', 'num_all_gyms', 'people_per_gym', 
     'straight_line_miles_to_coast', 'growth_rate_10yr', 
     'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 
     'gyms_within_20mi', 'lat', 'lon']
].copy()

underserved['rank'] = range(1, len(underserved) + 1)
underserved = underserved[[
    'rank', 'town_name', 'population', 'num_all_gyms', 'people_per_gym',
    'growth_rate_10yr', 'straight_line_miles_to_coast',
    'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 'gyms_within_20mi',
    'lat', 'lon'
]]
underserved.columns = [
    'Rank', 'City', 'Population', 'Total_Gyms', 'People_Per_Gym',
    'Growth_Rate_10yr_%', 'Miles_From_Coast',
    'Gyms_Within_3mi', 'Gyms_Within_5mi', 'Gyms_Within_10mi', 'Gyms_Within_20mi',
    'Latitude', 'Longitude'
]

# SHEET 2: TOP 25 FASTEST GROWING
fastest_growing = df_full[
    df_full['growth_rate_10yr'].notna()
].nlargest(25, 'growth_rate_10yr')[
    ['town_name', 'population_2010', 'population_2020', 
     'growth_rate_10yr', 'num_all_gyms', 'people_per_gym',
     'straight_line_miles_to_coast', 'pop_2027_projected',
     'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi',
     'gyms_within_20mi', 'lat', 'lon']
].copy()

fastest_growing['rank'] = range(1, len(fastest_growing) + 1)
fastest_growing = fastest_growing[[
    'rank', 'town_name', 'population_2010', 'population_2020',
    'growth_rate_10yr', 'pop_2027_projected', 'num_all_gyms', 'people_per_gym',
    'straight_line_miles_to_coast',
    'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 'gyms_within_20mi',
    'lat', 'lon'
]]
fastest_growing.columns = [
    'Rank', 'City', 'Pop_2010', 'Pop_2020', 'Growth_Rate_10yr_%', 
    'Pop_2027_Projected', 'Total_Gyms', 'People_Per_Gym',
    'Miles_From_Coast',
    'Gyms_Within_3mi', 'Gyms_Within_5mi', 'Gyms_Within_10mi', 'Gyms_Within_20mi',
    'Latitude', 'Longitude'
]

# SHEET 3: TOP 25 INVESTMENT OPPORTUNITIES
df_scored = df_full[
    (df_full['num_all_gyms'] > 0) & 
    (df_full['growth_rate_10yr'].notna()) & 
    (df_full['population'] >= 5000)
].copy()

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
top_investments = top_investments[[
    'rank', 'town_name', 'population', 'growth_rate_10yr',
    'num_all_gyms', 'people_per_gym', 'investment_score',
    'pop_2027_projected', 'straight_line_miles_to_coast',
    'gyms_within_3mi', 'gyms_within_5mi', 'gyms_within_10mi', 
    'gyms_within_20mi', 'lat', 'lon'
]]
top_investments.columns = [
    'Rank', 'City', 'Population_2020', 'Growth_Rate_10yr_%',
    'Total_Gyms', 'People_Per_Gym', 'Investment_Score',
    'Pop_2027_Projected', 'Miles_From_Coast',
    'Gyms_Within_3mi', 'Gyms_Within_5mi', 'Gyms_Within_10mi', 'Gyms_Within_20mi',
    'Latitude', 'Longitude'
]

# ============================================================================
# SAVE TO EXCEL
# ============================================================================

print("\nSaving to Excel...")

output_file = 'texas_gym_analysis_with_projections.xlsx'

with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    # Original sheets with fixed coords
    df_full.to_excel(writer, sheet_name='towns_with_projections', index=False)
    df_proj.to_excel(writer, sheet_name='projections_only', index=False)
    df_cohorts.to_excel(writer, sheet_name='cohort_statistics', index=False)
    
    # New insights sheets
    underserved.to_excel(writer, sheet_name='TOP_25_Underserved', index=False)
    fastest_growing.to_excel(writer, sheet_name='TOP_25_Fastest_Growing', index=False)
    top_investments.to_excel(writer, sheet_name='TOP_25_Best_Opportunities', index=False)

print(f"+ Saved to: {output_file}")

# Also update the main analysis file
print("\nReplacing main analysis file...")
import shutil
shutil.copy('texas_gym_analysis_FIXED_COORDS.xlsx', 'texas_gym_analysis.xlsx')
print("+ Updated: texas_gym_analysis.xlsx")

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

print(f"\n+ Fixed {len(df_fixed)} cities with corrected coordinates")
print(f"+ Created 3 insights sheets:")
print(f"   1. TOP_25_Underserved - {len(underserved)} cities")
print(f"   2. TOP_25_Fastest_Growing - {len(fastest_growing)} cities")
print(f"   3. TOP_25_Best_Opportunities - {len(top_investments)} cities")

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

