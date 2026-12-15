#!/usr/bin/env python3
"""Test FIPS code formatting and API calls."""

import requests
import pandas as pd

# Load Excel
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

print("="*70)
print("TESTING FIPS CODE FORMATTING")
print("="*70)

# Test first 5 cities
for i, row in df.head(5).iterrows():
    town_name = row['town_name']
    fips_raw = row['census_fips']
    
    # Old method (broken)
    fips_old = str(fips_raw)[2:] if len(str(fips_raw)) >= 5 else str(fips_raw)
    
    # New method (fixed)
    fips_int = int(fips_raw)
    fips_new = f"{fips_int:05d}"
    
    print(f"\n{town_name}:")
    print(f"  Raw from Excel: {fips_raw}")
    print(f"  Old method: '{fips_old}' (WRONG)")
    print(f"  New method: '{fips_new}' (CORRECT)")
    
    # Test API call with new FIPS
    url = "https://api.census.gov/data/2022/acs/acs1"
    params = {
        'get': 'B01003_001E,NAME',
        'for': f'place:{fips_new}',
        'in': 'state:48'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if len(data) > 1:
                pop = int(data[1][0])
                print(f"  API Result: Population 2022 = {pop:,} SUCCESS")
            else:
                print(f"  API Result: No data available")
        else:
            print(f"  API Result: Error {response.status_code}")
    except Exception as e:
        print(f"  API Result: Error - {e}")

print("\n" + "="*70)
print("TEST COMPLETE - If you see populations above, the fix works!")
print("="*70)

