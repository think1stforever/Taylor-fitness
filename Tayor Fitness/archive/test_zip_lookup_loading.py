import os
import json

zip_lookup_file = 'texas_cities_zip_codes.json'

print(f"Current directory: {os.getcwd()}")
print(f"Checking for: {zip_lookup_file}")
print(f"File exists: {os.path.exists(zip_lookup_file)}")

if os.path.exists(zip_lookup_file):
    with open(zip_lookup_file, 'r') as f:
        zip_lookup = json.load(f)
    
    print(f"Loaded {len(zip_lookup)} entries")
    
    test_city = "San Diego city"
    zip_code = zip_lookup.get(test_city)
    print(f"\n{test_city}: {zip_code}")
else:
    print("FILE NOT FOUND!")
    print("\nFiles in current directory:")
    for f in os.listdir('.'):
        if 'zip' in f.lower():
            print(f"  - {f}")

