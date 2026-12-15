#!/usr/bin/env python3
import pandas as pd

df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')
cities = df[df['town_name'].isin(['Little Elm city', 'Paloma Creek South CDP', 'Big Spring city'])]

print("Problem cities:")
for _, c in cities.iterrows():
    print(f"\n{c['town_name']}:")
    print(f"  Coords: {c['lat']:.4f}, {c['lon']:.4f}")
    print(f"  Census FIPS: {c['census_fips']}")
    print(f"  Population: {int(c['population']):,}")

