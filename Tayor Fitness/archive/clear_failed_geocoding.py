#!/usr/bin/env python3
"""Clear geocoding cache for cities that failed, so we can retry them."""

import json
from pathlib import Path

def main():
    geocoding_dir = Path('raw/geocoding')
    
    if not geocoding_dir.exists():
        print("No geocoding cache found")
        return
    
    # Load all places from Census
    census_file = Path('raw/census_places_all_tx.json')
    if not census_file.exists():
        print("Census data not found")
        return
    
    with open(census_file, 'r') as f:
        all_places = json.load(f)
    
    print(f"Total places from Census: {len(all_places)}")
    
    # Check which ones have geocoding cache
    cached_cities = []
    failed_cities = []
    
    for place in all_places:
        city_name = place['name']
        cache_file = geocoding_dir / f"geocode_{city_name}_TX.json"
        
        if cache_file.exists():
            # Check if it has valid coordinates
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    if data.get('lat') and data.get('lon'):
                        cached_cities.append(city_name)
                    else:
                        failed_cities.append((city_name, cache_file))
            except:
                failed_cities.append((city_name, cache_file))
        else:
            failed_cities.append((city_name, None))
    
    print(f"Cities with successful geocoding: {len(cached_cities)}")
    print(f"Cities without valid geocoding: {len(failed_cities)}")
    print()
    
    if failed_cities:
        print("Do you want to:")
        print("1. Clear ALL geocoding cache and retry everything")
        print("2. Keep successful geocoding, retry only failed cities")
        print("3. Just see the list of failed cities")
        
        choice = input("\nEnter choice (1/2/3): ").strip()
        
        if choice == "1":
            # Delete all geocoding cache
            count = 0
            for cache_file in geocoding_dir.glob('*.json'):
                cache_file.unlink()
                count += 1
            print(f"\nDeleted {count} geocoding cache files")
            print("Re-run gym_analysis.py to retry all geocoding")
        
        elif choice == "2":
            # Delete only failed/missing geocoding
            count = 0
            for city_name, cache_file in failed_cities:
                if cache_file and cache_file.exists():
                    cache_file.unlink()
                    count += 1
            print(f"\nDeleted {count} failed geocoding cache files")
            print(f"Kept {len(cached_cities)} successful geocoding cache files")
            print("Re-run gym_analysis.py to retry failed geocoding")
        
        elif choice == "3":
            print("\nCities without valid geocoding:")
            for i, (city_name, _) in enumerate(failed_cities[:50], 1):
                print(f"  {i}. {city_name}")
            if len(failed_cities) > 50:
                print(f"  ... and {len(failed_cities) - 50} more")
        
        else:
            print("Invalid choice")

if __name__ == '__main__':
    main()


