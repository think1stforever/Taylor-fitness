#!/usr/bin/env python3
"""Debug why San Diego keeps getting wrong coordinates."""

import requests
import json

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

here_api_key = config.get('HERE_API_KEY', '')

# Load ZIP database
with open('texas_cities_zip_codes.json', 'r') as f:
    zip_lookup = json.load(f)

san_diego_zip = zip_lookup.get('San Diego city', None)

print("="*80)
print("DEBUGGING SAN DIEGO GEOCODING")
print("="*80)

print(f"\nSan Diego ZIP from database: {san_diego_zip}")

# Test different query formats
test_queries = [
    f"San Diego, {san_diego_zip}, TX",
    f"{san_diego_zip}, TX",
    "San Diego, 78384, TX",
    "78384, TX, USA",
    "San Diego, Duval County, Texas",
    "San Diego, Texas, USA"
]

print("\nTesting different geocoding queries:\n")

for query in test_queries:
    print(f"Query: '{query}'")
    
    url = "https://geocode.search.hereapi.com/v1/geocode"
    params = {
        'q': query,
        'apiKey': here_api_key,
        'limit': 3,  # Get top 3 results
        'in': 'countryCode:USA'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if items:
                for i, item in enumerate(items[:3], 1):
                    pos = item.get('position', {})
                    lat = pos.get('lat')
                    lon = pos.get('lng')
                    title = item.get('title', '')
                    address = item.get('address', {})
                    
                    print(f"  Result {i}: {lat:.4f}, {lon:.4f}")
                    print(f"    Title: {title}")
                    print(f"    County: {address.get('county', 'N/A')}")
                    
                    # Check if it's the right San Diego
                    if 27.5 <= lat <= 28.0 and -98.5 <= lon <= -98.0:
                        print(f"    + THIS IS CORRECT SAN DIEGO!")
                    else:
                        print(f"    X Wrong location")
            else:
                print(f"  No results")
        else:
            print(f"  API Error: {response.status_code}")
        
        print()
        
    except Exception as e:
        print(f"  Error: {e}\n")

print("="*80)
print("ANALYSIS")
print("="*80)
print("""
If none of the queries return coordinates near 27.76, -98.24,
then San Diego, TX may not be in HERE's database correctly.

SOLUTIONS:
1. Manually set San Diego coordinates in the code
2. Use a different geocoding service for this city
3. Check if it's listed under a different name in Census
""")

