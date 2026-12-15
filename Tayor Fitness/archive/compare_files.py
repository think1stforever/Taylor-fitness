#!/usr/bin/env python3
import pandas as pd

df1 = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
df2 = pd.read_excel('texas_gym_analysis_CENSUS_FIXED.xlsx', sheet_name='towns_summary')

cities = ['Little Elm city', 'Paloma Creek South CDP']

print("Comparing files:\n")
for city in cities:
    c1 = df1[df1['town_name']==city].iloc[0]
    c2 = df2[df2['town_name']==city].iloc[0]
    print(f"{city}:")
    print(f"  texas_gym_analysis.xlsx: {c1['lat']:.4f}, {c1['lon']:.4f}")
    print(f"  CENSUS_FIXED.xlsx:       {c2['lat']:.4f}, {c2['lon']:.4f}")
    print()

