#!/usr/bin/env python3
"""
Test alternative APIs for 2021-2023 population data at place level.
"""

import requests
import json

def test_acs_1year(year, place_fips="4545000"):
    """Test ACS 1-year estimates (only available for cities >65k population)."""
    print(f"\n{'='*70}")
    print(f"TESTING ACS 1-YEAR ESTIMATES: {year}")
    print('='*70)
    
    try:
        url = f'https://api.census.gov/data/{year}/acs/acs1'
        params = {
            'get': 'NAME,B01003_001E',  # B01003_001E = Total Population
            'for': f'place:{place_fips}',
            'in': 'state:48'
        }
        
        print(f"URL: {url}")
        print(f"Params: {params}")
        
        response = requests.get(url, params=params, timeout=15)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS! Data retrieved:")
            print(f"{json.dumps(data, indent=4)}")
            
            if len(data) > 1:
                population = int(data[1][1]) if data[1][1] else None
                print(f"\nParsed Population for {year}: {population:,}")
                return population
        else:
            print(f"Failed: {response.text[:300]}")
            
    except Exception as e:
        print(f"Error: {e}")
    
    return None

def test_pep_charv_2023(place_fips="4545000"):
    """Test 2023 PEP CHARV endpoint."""
    print(f"\n{'='*70}")
    print(f"TESTING 2023 PEP CHARV (Characteristics by Vintage)")
    print('='*70)
    
    # First, let's see what variables are available
    try:
        variables_url = 'https://api.census.gov/data/2023/pep/charv/variables.json'
        print(f"\nFetching available variables...")
        
        response = requests.get(variables_url, timeout=15)
        if response.status_code == 200:
            variables = response.json()
            print(f"Variables available:")
            
            # Look for population-related variables
            pop_vars = []
            for var_name, var_info in variables.get('variables', {}).items():
                label = var_info.get('label', '')
                if 'population' in label.lower() or 'pop' in var_name.lower():
                    pop_vars.append((var_name, label))
                    if len(pop_vars) <= 10:  # Show first 10
                        print(f"  {var_name}: {label}")
            
            print(f"\n... and {len(pop_vars)} total population-related variables")
    except Exception as e:
        print(f"Error fetching variables: {e}")
    
    # Try to get data for Lubbock
    try:
        url = 'https://api.census.gov/data/2023/pep/charv'
        
        # Test different variable names
        test_vars = ['POP', 'POP_2023', 'POPESTIMATE', 'POPESTIMATE2023', 'TOT_POP']
        
        for var in test_vars:
            print(f"\nTrying variable: {var}")
            params = {
                'get': f'{var},NAME',
                'for': f'place:{place_fips}',
                'in': 'state:48'
            }
            
            response = requests.get(url, params=params, timeout=15)
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"  SUCCESS!")
                print(f"  Data: {json.dumps(data, indent=4)}")
                return data
            elif response.status_code == 400:
                # Try to get error details
                try:
                    error = response.json()
                    print(f"  Error: {error}")
                except:
                    print(f"  Error: {response.text[:200]}")
    
    except Exception as e:
        print(f"Error: {e}")
    
    return None

def test_acs_5year(year, place_fips="4545000"):
    """Test ACS 5-year estimates (available for all cities)."""
    print(f"\n{'='*70}")
    print(f"TESTING ACS 5-YEAR ESTIMATES: {year}")
    print('='*70)
    
    try:
        url = f'https://api.census.gov/data/{year}/acs/acs5'
        params = {
            'get': 'NAME,B01003_001E',  # B01003_001E = Total Population
            'for': f'place:{place_fips}',
            'in': 'state:48'
        }
        
        print(f"URL: {url}")
        print(f"Params: {params}")
        
        response = requests.get(url, params=params, timeout=15)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS! Data retrieved:")
            print(f"{json.dumps(data, indent=4)}")
            
            if len(data) > 1:
                population = int(data[1][1]) if data[1][1] else None
                print(f"\nParsed Population for {year}: {population:,}")
                print(f"Note: This is a 5-year estimate ({year-4}-{year}), not a single year")
                return population
        else:
            print(f"Failed: {response.text[:300]}")
            
    except Exception as e:
        print(f"Error: {e}")
    
    return None

def main():
    print("="*70)
    print("ALTERNATIVE POPULATION DATA API TESTER")
    print("="*70)
    print("\nTesting with Lubbock, TX (place FIPS: 4545000)")
    print("Target: Get 2021, 2022, 2023 population estimates")
    
    results = {}
    
    # Test ACS 1-year (for cities >65k only)
    print("\n\n" + "="*70)
    print("APPROACH 1: ACS 1-YEAR ESTIMATES")
    print("="*70)
    print("Note: Only available for cities with population >= 65,000")
    
    for year in [2023, 2022, 2021]:
        pop = test_acs_1year(year)
        if pop:
            results[f'acs1_{year}'] = pop
    
    # Test ACS 5-year (for all cities)
    print("\n\n" + "="*70)
    print("APPROACH 2: ACS 5-YEAR ESTIMATES")
    print("="*70)
    print("Note: Available for all cities, but data represents 5-year average")
    
    for year in [2023, 2022, 2021]:
        pop = test_acs_5year(year)
        if pop:
            results[f'acs5_{year}'] = pop
    
    # Test 2023 PEP CHARV
    print("\n\n" + "="*70)
    print("APPROACH 3: 2023 PEP CHARV")
    print("="*70)
    
    test_pep_charv_2023()
    
    # Summary
    print("\n\n" + "="*70)
    print("RESULTS SUMMARY")
    print("="*70)
    
    if results:
        print("\nPopulation data retrieved:")
        for key, value in results.items():
            print(f"  {key}: {value:,}")
        
        print("\n" + "="*70)
        print("RECOMMENDATION")
        print("="*70)
        
        if any('acs1' in k for k in results.keys()):
            print("\n✓ ACS 1-YEAR ESTIMATES WORK!")
            print("  - Available for cities with population >= 65,000")
            print("  - Single-year estimates (most accurate for recent years)")
            print("  - Released annually (latest is usually from previous year)")
            print("\n  Implementation:")
            print("  - Use ACS 1-year for cities >= 65k")
            print("  - Use ACS 5-year for cities < 65k (5-year average)")
        else:
            print("\nACS 1-year not available for this city.")
            print("Must use ACS 5-year estimates (5-year average) or")
            print("download CSV files from Census website manually.")
    else:
        print("\nNo working API endpoints found at place level.")
        print("\nAlternative: Download CSV files from Census Data Center")
        print("URL: https://www.census.gov/data/tables/time-series/demo/popest/2020s-total-cities-and-towns.html")

if __name__ == "__main__":
    main()

