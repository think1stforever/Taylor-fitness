import json
import requests

# Load ZIP database
with open('texas_cities_zip_codes.json', 'r') as f:
    zip_lookup = json.load(f)

# Check if San Diego is in the lookup
test_names = ["San Diego city", "San Diego", "San Diego city,"]

print("Checking ZIP database for San Diego:\n")

for name in test_names:
    zip_code = zip_lookup.get(name)
    print(f"  '{name}': {zip_code}")

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

here_api_key = config.get('HERE_API_KEY', '')

# Test the exact queries that would be used
city_name = "San Diego city"
zip_code = zip_lookup.get(city_name)

print(f"\nZIP code found: {zip_code}")

if zip_code:
    print("\nTesting queries that code would use:\n")
    
    queries = [
        f"{city_name}, {zip_code}, TX",
        f"{zip_code}, TX",
        f"{city_name}, Texas City Hall",
        f"{city_name}, Texas, USA"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"Query {i}: '{query}'")
        
        url = "https://geocode.search.hereapi.com/v1/geocode"
        params = {
            'q': query,
            'apiKey': here_api_key,
            'limit': 1,
            'in': 'countryCode:USA'
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            if items:
                pos = items[0].get('position', {})
                lat = pos.get('lat')
                lon = pos.get('lng')
                print(f"  Result: {lat:.4f}, {lon:.4f}")
                
                if 27.5 <= lat <= 28.0:
                    print(f"  + CORRECT!")
                    break  # This is what the code would do
                else:
                    print(f"  X Wrong")
            else:
                print(f"  No results - would continue to next query")
        else:
            print(f"  API error: {response.status_code}")
        
        print()

print("\nConclusion: The FIRST query to return valid Texas coordinates wins.")
print("If ZIP query fails/times out, non-ZIP queries are used.")

