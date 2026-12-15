#!/usr/bin/env python3
"""Check final files."""

import pandas as pd

print("="*80)
print("FINAL FILES CHECK")
print("="*80)

print("\n1. texas_gym_analysis.xlsx")
df_cities = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
print(f"   - {len(df_cities)} cities")
print(f"   - {len(df_gyms):,} gyms")

print("\n2. texas_gym_analysis_with_projections.xlsx")
xl = pd.ExcelFile('texas_gym_analysis_with_projections.xlsx')
print(f"   Sheets ({len(xl.sheet_names)}):")
for i, sheet in enumerate(xl.sheet_names, 1):
    df = pd.read_excel(xl, sheet_name=sheet)
    print(f"     {i}. {sheet:<30s} - {len(df)} rows")

print("\n" + "="*80)
print("++ BOTH FILES VERIFIED")
print("="*80)

