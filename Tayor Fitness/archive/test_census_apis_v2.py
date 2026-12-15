#!/usr/bin/env python3
"""Test more Census Bureau API endpoints to find yearly population data."""

import requests
import json

def test_available_datasets():
    """List all available Census datasets."""
    print("\n" + "="*70)
    print("TEST: List ALL Available Census Datasets")
    print("="*70)
    
    url = "https://api.census.gov/data.json"
    
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            data = response.json()
            datasets = data.get('dataset', [])
            
            print(f"\nFound {len(datasets)} datasets. Filtering for relevant ones...\n")
            
            relevant_datasets = []
            for ds in datasets:
                title = ds.get('title', '').lower()
                identifier = ds.get('identifier', '')
                
                # Look for PEP or population estimates from 2021+
                if any(keyword in title for keyword in ['population estimates', 'pep', '2021', '2022', '2023']):
                    if 'place' in title or 'subcounty' in title or 'city' in title:
                        relevant_datasets.append({
                            'title': ds.get('title'),
                            'identifier': identifier,
                            'url': ds.get('distribution', [{}])[0].get('accessURL', 'N/A')
                        })
            
            print(f"Found {len(relevant_datasets)} relevant datasets:\n")
            for i, ds in enumerate(relevant_datasets[:20], 1):  # Show first 20
                print(f"{i}. {ds['title']}")
                print(f"   API: {ds['identifier']}")
                print(f"   URL: {ds['url']}\n")
            
            return relevant_datasets
        else:
            print(f"Failed: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error: {e}")
        return []

def test_acs_1year():
    """Test ACS 1-Year estimates for recent single-year data."""
    print("\n" + "="*70)
    print("TEST: ACS 1-Year Estimates (2021, 2022)")
    print("="*70)
    
    years = [2022, 2021]
    
    for year in years:
        base_url = f"https://api.census.gov/data/{year}/acs/acs1"
        
        params = {
            "get": "B01003_001E,NAME",  # Total population
            "for": "place:45000",
            "in": "state:48"
        }
        
        try:
            response = requests.get(base_url, params=params, timeout=10)
            print(f"\nACS {year} 1-Year:")
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"  SUCCESS! Data: {json.dumps(data, indent=4)}")
                if len(data) > 1:
                    pop = data[1][0]
                    print(f"  Population: {int(pop):,}")
            else:
                print(f"  Failed: {response.text[:200]}")
        except Exception as e:
            print(f"  Error: {e}")

def test_decennial_2020():
    """Test Decennial 2020 with detailed tables."""
    print("\n" + "="*70)
    print("TEST: Decennial Census 2020 Detailed")
    print("="*70)
    
    base_url = "https://api.census.gov/data/2020/dec/pl"
    
    params = {
        "get": "P1_001N,NAME",  # Total population
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS! Data: {json.dumps(data, indent=2)}")
            if len(data) > 1:
                pop = data[1][0]
                print(f"\n2020 Census Population: {int(pop):,}")
        else:
            print(f"Failed: {response.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

def test_pep_2019():
    """Test if PEP 2019 (pre-2020) API still works."""
    print("\n" + "="*70)
    print("TEST: PEP 2019 Vintage (Pre-2020 format)")
    print("="*70)
    
    base_url = "https://api.census.gov/data/2019/pep/population"
    
    params = {
        "get": "POP,GEONAME",
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS! Data: {json.dumps(data, indent=2)}")
        else:
            print(f"Failed: {response.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

def test_acs_multiple_years():
    """Test ACS 5-Year for multiple recent years."""
    print("\n" + "="*70)
    print("TEST: ACS 5-Year for Multiple Years (2019-2022)")
    print("="*70)
    
    years = [2022, 2021, 2020, 2019]
    populations = {}
    
    for year in years:
        base_url = f"https://api.census.gov/data/{year}/acs/acs5"
        
        params = {
            "get": "B01003_001E,NAME",
            "for": "place:45000",
            "in": "state:48"
        }
        
        try:
            response = requests.get(base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if len(data) > 1:
                    pop = int(data[1][0])
                    populations[year] = pop
                    print(f"+ ACS {year} (5-year): {pop:,}")
            else:
                print(f"X ACS {year} (5-year): Failed - {response.status_code}")
        except Exception as e:
            print(f"X ACS {year} (5-year): Error - {e}")
    
    if populations:
        print("\n" + "-"*70)
        print("Growth trend from ACS 5-year estimates:")
        years_sorted = sorted(populations.keys())
        for i in range(1, len(years_sorted)):
            prev_year = years_sorted[i-1]
            curr_year = years_sorted[i]
            prev_pop = populations[prev_year]
            curr_pop = populations[curr_year]
            growth = ((curr_pop - prev_pop) / prev_pop) * 100
            print(f"  {prev_year} -> {curr_year}: {growth:+.2f}%")

def main():
    print("="*70)
    print("EXPANDED CENSUS API TESTING")
    print("="*70)
    print("\nSearching for yearly population estimates (2021-2023)...")
    
    # First, see what datasets are available
    datasets = test_available_datasets()
    
    # Test known endpoints
    test_acs_1year()
    test_acs_multiple_years()
    test_decennial_2020()
    test_pep_2019()
    
    print("\n" + "="*70)
    print("RECOMMENDATION")
    print("="*70)
    print("\nBased on testing, the best approach is:")
    print("1. Use ACS 5-Year estimates for 2021-2022 as proxies")
    print("2. Use 2020 Decennial Census as baseline")
    print("3. Calculate growth trends from ACS data")
    print("\nNote: Census PEP API for 2021+ appears unavailable via API.")
    print("They may only be available via bulk data downloads.")

if __name__ == "__main__":
    main()


