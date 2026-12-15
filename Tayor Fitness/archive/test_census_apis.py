#!/usr/bin/env python3
"""Test different Census Bureau API endpoints to find 2021-2023 population data."""

import requests
import json
from typing import Dict, List

def test_pep_endpoint_1():
    """Test Population Estimates Program - Post-2020 vintages."""
    print("\n" + "="*70)
    print("TEST 1: PEP Post-2020 Vintages API")
    print("="*70)
    
    # Try to get 2023 estimates for a sample city (Lubbock, TX)
    # Lubbock city FIPS: 48303 (state: 48, place: 45000)
    
    base_url = "https://api.census.gov/data/2023/pep/population"
    
    params = {
        "get": "POP_2023,NAME",
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Data: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_pep_endpoint_2():
    """Test PEP with different variable names."""
    print("\n" + "="*70)
    print("TEST 2: PEP with POPESTIMATE variable")
    print("="*70)
    
    base_url = "https://api.census.gov/data/2022/pep/population"
    
    params = {
        "get": "POPESTIMATE,NAME",
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Data: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_pep_endpoint_3():
    """Test PEP subcounty estimates."""
    print("\n" + "="*70)
    print("TEST 3: PEP Subcounty Estimates")
    print("="*70)
    
    base_url = "https://api.census.gov/data/2021/pep/population"
    
    params = {
        "get": "POP,GEONAME",
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Data: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_pep_endpoint_4():
    """Test PEP characteristics endpoint."""
    print("\n" + "="*70)
    print("TEST 4: PEP Characteristics API")
    print("="*70)
    
    base_url = "https://api.census.gov/data/2022/pep/charagegroups"
    
    params = {
        "get": "POP,NAME",
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Data: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_pep_endpoint_5():
    """Test vintage 2023 endpoint with different path."""
    print("\n" + "="*70)
    print("TEST 5: Vintage 2023 estimates")
    print("="*70)
    
    # Try the vintage format
    base_url = "https://api.census.gov/data/2023/pep/sub"
    
    params = {
        "get": "POPESTIMATE,NAME",
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Data: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_pep_endpoint_6():
    """Test listing available variables for 2022."""
    print("\n" + "="*70)
    print("TEST 6: List available variables for 2022 PEP")
    print("="*70)
    
    url = "https://api.census.gov/data/2022/pep/population/variables.json"
    
    try:
        response = requests.get(url, timeout=10)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("\nAvailable variables:")
            # Look for population-related variables
            for var_name, var_info in data.get('variables', {}).items():
                label = var_info.get('label', '')
                if any(keyword in label.lower() for keyword in ['population', 'estimate', 'pop']):
                    print(f"  {var_name}: {label}")
            return True
        else:
            print(f"Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_pep_endpoint_7():
    """Test 2021 PEP with various variable combinations."""
    print("\n" + "="*70)
    print("TEST 7: Try 2021 with different variables")
    print("="*70)
    
    base_url = "https://api.census.gov/data/2021/pep/population"
    
    # Try different variable names
    var_options = [
        "POP_2021",
        "POPESTIMATE2021", 
        "POPESTIMATE",
        "POP",
        "POPULATION"
    ]
    
    for var in var_options:
        params = {
            "get": f"{var},NAME",
            "for": "place:45000",
            "in": "state:48"
        }
        
        try:
            response = requests.get(base_url, params=params, timeout=10)
            print(f"\nTrying variable: {var}")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"SUCCESS! Data: {json.dumps(data, indent=2)}")
                return True
            else:
                print(f"Failed: {response.text[:100]}")
        except Exception as e:
            print(f"Error: {e}")
    
    return False

def test_acs_endpoint():
    """Test American Community Survey for recent population."""
    print("\n" + "="*70)
    print("TEST 8: ACS 5-Year Estimates (Most Recent)")
    print("="*70)
    
    # Try ACS 2022 (most recent available)
    base_url = "https://api.census.gov/data/2022/acs/acs5"
    
    params = {
        "get": "B01003_001E,NAME",  # Total population
        "for": "place:45000",
        "in": "state:48"
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success! ACS 2022 Data: {json.dumps(data, indent=2)}")
            print("\nNote: ACS 2022 represents average over 2018-2022")
            return True
        else:
            print(f"Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    print("="*70)
    print("TESTING CENSUS BUREAU API ENDPOINTS FOR 2021-2023 POPULATION DATA")
    print("="*70)
    print("\nTarget: Lubbock city, TX (FIPS: 48-45000)")
    print("Known population: ~257,000 (2020 Census)")
    
    tests = [
        ("PEP 2023 API", test_pep_endpoint_1),
        ("PEP POPESTIMATE", test_pep_endpoint_2),
        ("PEP Subcounty", test_pep_endpoint_3),
        ("PEP Characteristics", test_pep_endpoint_4),
        ("Vintage 2023", test_pep_endpoint_5),
        ("List Variables", test_pep_endpoint_6),
        ("2021 Variables", test_pep_endpoint_7),
        ("ACS 5-Year", test_acs_endpoint)
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            success = test_func()
            results[test_name] = "SUCCESS" if success else "FAILED"
        except Exception as e:
            results[test_name] = f"ERROR: {e}"
    
    print("\n" + "="*70)
    print("SUMMARY OF RESULTS")
    print("="*70)
    for test_name, result in results.items():
        status = "+" if result == "SUCCESS" else "X"
        print(f"{status} {test_name}: {result}")
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("If any test succeeded, we can use that endpoint to fetch all city data.")
    print("If all failed, we may need to:")
    print("  1. Use ACS data as proxy for recent estimates")
    print("  2. Download CSV files from Census data portal")
    print("  3. Use interpolation between 2020 and ACS 2022")

if __name__ == "__main__":
    main()


