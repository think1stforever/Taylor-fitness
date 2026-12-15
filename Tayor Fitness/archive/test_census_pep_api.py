#!/usr/bin/env python3
"""
Test different Census Population Estimates Program (PEP) API endpoints
to find the correct format for 2021-2023 data.
"""

import requests
import json

def test_endpoint(year, place_fips="4545000"):  # Test with Lubbock
    """Test different API endpoint formats for a given year."""
    
    print(f"\n{'='*70}")
    print(f"TESTING YEAR: {year}")
    print('='*70)
    
    # Test various endpoint formats
    endpoints = [
        # Format 1: /pep/population
        {
            'name': 'PEP Population (standard)',
            'url': f'https://api.census.gov/data/{year}/pep/population',
            'params': {
                'get': 'POP,NAME',
                'for': f'place:{place_fips}',
                'in': 'state:48'
            }
        },
        # Format 2: /pep/charagegroups
        {
            'name': 'PEP Characteristic Age Groups',
            'url': f'https://api.census.gov/data/{year}/pep/charagegroups',
            'params': {
                'get': 'POP,NAME',
                'for': f'place:{place_fips}',
                'in': 'state:48'
            }
        },
        # Format 3: Different variable names
        {
            'name': 'PEP with POP_<year>',
            'url': f'https://api.census.gov/data/{year}/pep/population',
            'params': {
                'get': f'POP_{year},NAME',
                'for': f'place:{place_fips}',
                'in': 'state:48'
            }
        },
        # Format 4: Vintage format
        {
            'name': 'PEP Vintage Format',
            'url': f'https://api.census.gov/data/{year}/pep/populationcharacteristics',
            'params': {
                'get': 'POP,NAME',
                'for': f'place:{place_fips}',
                'in': 'state:48'
            }
        },
    ]
    
    for endpoint in endpoints:
        try:
            print(f"\n{endpoint['name']}:")
            print(f"  URL: {endpoint['url']}")
            print(f"  Params: {endpoint['params']}")
            
            response = requests.get(endpoint['url'], params=endpoint['params'], timeout=15)
            
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"  SUCCESS! Data retrieved:")
                print(f"  {json.dumps(data, indent=4)}")
                return endpoint, data
            else:
                print(f"  Failed: {response.text[:200]}")
                
        except Exception as e:
            print(f"  Error: {e}")
    
    return None, None

def list_available_datasets():
    """List all available PEP datasets."""
    print("\n" + "="*70)
    print("LISTING AVAILABLE CENSUS DATASETS")
    print("="*70)
    
    try:
        url = "https://api.census.gov/data.json"
        response = requests.get(url, timeout=15)
        
        if response.status_code == 200:
            datasets = response.json()
            
            print("\nPopulation Estimates Program (PEP) datasets:")
            pep_datasets = []
            
            for dataset in datasets.get('dataset', []):
                title = dataset.get('title', '')
                identifier = dataset.get('identifier', '')
                
                if 'pep' in identifier.lower() or 'population estimates' in title.lower():
                    if any(year in identifier for year in ['2021', '2022', '2023']):
                        pep_datasets.append({
                            'title': title,
                            'identifier': identifier,
                            'url': dataset.get('distribution', [{}])[0].get('accessURL', '') if dataset.get('distribution') else ''
                        })
            
            for ds in pep_datasets:
                print(f"\n  Title: {ds['title']}")
                print(f"  ID: {ds['identifier']}")
                print(f"  URL: {ds['url']}")
        
    except Exception as e:
        print(f"Error listing datasets: {e}")

def main():
    print("="*70)
    print("CENSUS POPULATION ESTIMATES API TESTER")
    print("="*70)
    print("\nTesting with Lubbock, TX (place FIPS: 4545000)")
    
    # First, list available datasets
    list_available_datasets()
    
    # Test each year
    years_to_test = [2023, 2022, 2021]
    
    working_endpoints = {}
    
    for year in years_to_test:
        endpoint, data = test_endpoint(year)
        if endpoint:
            working_endpoints[year] = endpoint
            print(f"\n*** WORKING ENDPOINT FOUND FOR {year}! ***")
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    if working_endpoints:
        print("\nWorking endpoints found:")
        for year, endpoint in working_endpoints.items():
            print(f"\n  {year}:")
            print(f"    URL: {endpoint['url']}")
            print(f"    Params: {endpoint['params']}")
    else:
        print("\nNo working endpoints found. Alternative approaches:")
        print("  1. Use Census data download center (CSV files)")
        print("  2. Use ACS 1-year estimates (different from PEP)")
        print("  3. Wait for Census Bureau to update API documentation")

if __name__ == "__main__":
    main()

