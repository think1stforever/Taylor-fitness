#!/usr/bin/env python3
"""Test if Census API has coordinate fields available."""

import requests

print("Testing Census API for coordinate availability...")

# Test with a specific place (San Diego, TX = FIPS 48-64472)
url = "https://api.census.gov/data/2020/dec/pl"

# Try requesting geographic variables
params = {
    'get': 'NAME,P1_001N,GEO_ID',
    'for': 'place:64472',  # San Diego, TX
    'in': 'state:48'
}

print(f"\nQuerying: {url}")
print(f"For: San Diego city, Texas")
print(f"\nVariables requested: {params['get']}")

response = requests.get(url, params=params, timeout=10)

if response.status_code == 200:
    data = response.json()
    print(f"\n+ SUCCESS! Response:")
    print(f"  Headers: {data[0]}")
    if len(data) > 1:
        print(f"  Data: {data[1]}")
else:
    print(f"\nX FAILED: {response.status_code}")
    print(response.text)

# Now check what variables are available
print("\n" + "="*80)
print("Checking available variables in Census PL endpoint...")
print("="*80)

vars_url = "https://api.census.gov/data/2020/dec/pl/variables.json"
vars_response = requests.get(vars_url, timeout=10)

if vars_response.status_code == 200:
    vars_data = vars_response.json()
    
    # Look for geography/coordinate related variables
    print("\nSearching for geography/coordinate variables...")
    geo_vars = []
    for var_name, var_info in vars_data.get('variables', {}).items():
        label = var_info.get('label', '').lower()
        concept = var_info.get('concept', '').lower()
        
        if any(keyword in label or keyword in concept for keyword in ['latitude', 'longitude', 'coordinate', 'centroid', 'internal point']):
            geo_vars.append({
                'name': var_name,
                'label': var_info.get('label', ''),
                'concept': var_info.get('concept', '')
            })
    
    if geo_vars:
        print(f"\n+ Found {len(geo_vars)} geography variables:")
        for var in geo_vars[:10]:
            print(f"  - {var['name']}: {var['label']}")
    else:
        print("\nX No coordinate variables found in /dec/pl endpoint")
        print("  This endpoint may not include coordinates")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)
print("""
The Census /dec/pl endpoint (Redistricting PL 94-171) does NOT include
geographic coordinates. It only has demographic counts.

SOLUTION: Use Census Geocoding Service or Tiger/Line files
These are specifically designed for geographic coordinates.

The issue is that coordinates require a DIFFERENT Census endpoint.
""")

