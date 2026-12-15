#!/usr/bin/env python3
"""Test geocoding with ZIP codes to disambiguate duplicate city names."""

import requests
import json

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

here_api_key = config.get('HERE_API_KEY', '')

print("="*80)
print("TESTING ZIP CODE GEOCODING")
print("="*80)

# Test cases - cities with known geocoding issues
test_cases = [
    ('Alpine', '79830', 30.36, -103.66, 'West Texas Alpine (correct)'),
    ('Alpine', '78704', 30.26, -97.76, 'Austin area Alpine (wrong for our purpose)'),
    ('Killeen', '76540', 31.12, -97.73, 'Central Texas Killeen (Fort Hood area)'),
    ('San Diego', '78384', 27.76, -98.24, 'South Texas San Diego'),
]

print("\nTesting geocoding with ZIP codes:\n")

for city, zipcode, expected_lat, expected_lon, description in test_cases:
    print(f"\n{description}")
    print(f"  City: {city}, ZIP: {zipcode}")
    
    # Geocode with ZIP code
    url = "https://geocode.search.hereapi.com/v1/geocode"
    params = {
        'q': f"{city}, {zipcode}, TX",
        'apiKey': here_api_key,
        'limit': 1,
        'in': 'countryCode:USA'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if items:
                pos = items[0].get('position', {})
                lat = pos.get('lat')
                lon = pos.get('lng')
                title = items[0].get('title', '')
                
                print(f"  Result: {lat:.4f}, {lon:.4f}")
                print(f"  Title: {title}")
                
                # Check accuracy
                from math import radians, cos, sin, asin, sqrt
                lat1, lon1, lat2, lon2 = map(radians, [lat, lon, expected_lat, expected_lon])
                dlat = lat2 - lat1
                dlon = lon2 - lon1
                a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                c = 2 * asin(sqrt(a))
                distance = 3959 * c
                
                if distance < 5:
                    print(f"  + CORRECT! (within {distance:.1f} miles)")
                else:
                    print(f"  X Wrong ({distance:.1f} miles off)")
            else:
                print(f"  X No results")
        else:
            print(f"  X API Error: {response.status_code}")
    
    except Exception as e:
        print(f"  X Error: {e}")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)
print("""
If ZIP code geocoding works, we need to:

1. Get ZIP codes for all Census places from Census API
2. Update geocode_city() to use ZIP code in query
3. Re-run analysis with ZIP-code-enhanced geocoding

The Census API should have ZIP codes available via ZCTA
(ZIP Code Tabulation Area) geographic relationship files.
""")

