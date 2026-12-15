#!/usr/bin/env python3
"""Analyze demographics update results to show coverage and missing data."""

import pandas as pd
import numpy as np

# Load results
df = pd.read_csv('demographics_update_results.csv')

print("="*70)
print("DEMOGRAPHICS UPDATE ANALYSIS")
print("="*70)

# Overall summary
total = len(df)
success = (df['status'] == '+').sum()
partial = (df['status'] == '~').sum()
failed = (df['status'] == 'X').sum()

print(f"\nTotal cities: {total}")
print(f"  + Success (both 2021 & 2022): {success} ({success/total*100:.1f}%)")
print(f"  ~ Partial (one year only): {partial} ({partial/total*100:.1f}%)")
print(f"  X Failed (no data): {failed} ({failed/total*100:.1f}%)")

# Analyze by population
df_with_2020 = df[df['pop_2020'].notna()].copy()
if len(df_with_2020) > 0:
    print("\n" + "="*70)
    print("COVERAGE BY POPULATION SIZE")
    print("="*70)
    
    bins = [0, 10000, 20000, 50000, 100000, 500000]
    labels = ['<10k', '10k-20k', '20k-50k', '50k-100k', '100k+']
    
    df_with_2020['pop_bin'] = pd.cut(df_with_2020['pop_2020'], bins=bins, labels=labels, include_lowest=True)
    
    for pop_range in labels:
        subset = df_with_2020[df_with_2020['pop_bin'] == pop_range]
        if len(subset) > 0:
            success_pct = (subset['status'] == '+').sum() / len(subset) * 100
            print(f"\n{pop_range:10s}: {len(subset):3d} cities, {success_pct:5.1f}% have 2021+2022 data")

# Show successful cities
print("\n" + "="*70)
print("SAMPLE SUCCESSFUL CITIES (Top 10 by growth)")
print("="*70)
success_df = df[df['status'] == '+'].sort_values('growth_2022', ascending=False).head(10)
print(f"\n{'City':<30s} {'2020':>10s} {'2022':>10s} {'Growth':>8s}")
print("-"*70)
for _, row in success_df.iterrows():
    city = row['town'][:28]
    pop_2020 = f"{int(row['pop_2020']):,}" if pd.notna(row['pop_2020']) else "N/A"
    pop_2022 = f"{int(row['pop_2022']):,}" if pd.notna(row['pop_2022']) else "N/A"
    growth = f"{row['growth_2022']:+.2f}%" if pd.notna(row['growth_2022']) else "N/A"
    print(f"{city:<30s} {pop_2020:>10s} {pop_2022:>10s} {growth:>8s}")

# Show failed cities
print("\n" + "="*70)
print("SAMPLE FAILED CITIES (First 20)")
print("="*70)
failed_df = df[df['status'] == 'X'].head(20)
if len(failed_df) > 0:
    print(f"\n{'City':<30s} {'2020 Pop':>12s} {'Reason':<30s}")
    print("-"*70)
    for _, row in failed_df.iterrows():
        city = row['town'][:28]
        pop_2020 = f"{int(row['pop_2020']):,}" if pd.notna(row['pop_2020']) else "MISSING"
        
        # Determine reason for failure
        if pd.isna(row['pop_2020']):
            reason = "No 2020 Census data"
        elif row['pop_2020'] < 65000:
            reason = "Too small for ACS 1-Year (<65k)"
        else:
            reason = "Other API issue"
        
        print(f"{city:<30s} {pop_2020:>12s} {reason:<30s}")

# Why data is missing
print("\n" + "="*70)
print("WHY IS DATA MISSING?")
print("="*70)
print("""
The ACS 1-Year estimates are ONLY published for cities with:
  - Population >= 65,000

This is a Census Bureau policy to ensure statistical reliability.

For smaller cities, only ACS 5-Year estimates are available
(which are averages over 5 years, less useful for recent trends).

SOLUTIONS for small cities:
  1. Use 2020 Census as baseline
  2. Use ACS 5-Year 2022 (average 2018-2022) as proxy
  3. Calculate linear projection from 2010-2020 growth trend
""")

# Calculate how many cities fall into each category
no_2020_census = df[df['pop_2020'].isna()].shape[0]
too_small = df[(df['pop_2020'] < 65000) & (df['status'] == 'X')].shape[0]
api_issues = failed - no_2020_census - too_small

print(f"\nFailed cities breakdown:")
print(f"  - Missing 2020 Census data: {no_2020_census}")
print(f"  - Too small (<65k) for ACS 1-Year: {too_small}")
print(f"  - Other API issues: {api_issues}")

# Recommend next steps
print("\n" + "="*70)
print("RECOMMENDATIONS")
print("="*70)
print(f"""
1. For {success} cities with full data:
   - Use actual 2021, 2022 populations
   - Calculate precise growth rates

2. For {failed} smaller cities without ACS 1-Year:
   - Use 2020 Census as baseline
   - Estimate 2023 using 10-year trend (2010-2020)
   - Consider ACS 5-Year 2022 as additional data point

3. Run re-export script to update Excel:
   python re_export_with_demographics.py
""")

print("\n" + "="*70)
print("ANALYSIS COMPLETE")
print("="*70)

