#!/usr/bin/env python3
"""Update demographics data for all cities using ACS 1-Year estimates - FAST VERSION."""

import json
import os
import pandas as pd
import requests
import time
from datetime import datetime

def fetch_demographics_fast(place_fips: str, place_name: str) -> dict:
    """Fast fetch of demographics using only ACS 1-Year 2021, 2022."""
    demographics = {
        'population_2020': None,
        'population_2021': None,
        'population_2022': None,
        'population_2023': None,
        'growth_rate_2021': None,
        'growth_rate_2022': None
    }
    
    try:
        # Get 2020 Census
        url_2020 = "https://api.census.gov/data/2020/dec/pl"
        params_2020 = {
            'get': 'P1_001N,NAME',
            'for': f'place:{place_fips}',
            'in': 'state:48'
        }
        
        response_2020 = requests.get(url_2020, params=params_2020, timeout=15)
        if response_2020.status_code == 200:
            data_2020 = response_2020.json()
            if len(data_2020) > 1 and data_2020[1][0]:
                demographics['population_2020'] = int(data_2020[1][0])
        
        # Get ACS 1-Year 2021
        url_2021 = "https://api.census.gov/data/2021/acs/acs1"
        params_2021 = {
            'get': 'B01003_001E,NAME',
            'for': f'place:{place_fips}',
            'in': 'state:48'
        }
        
        response_2021 = requests.get(url_2021, params=params_2021, timeout=15)
        if response_2021.status_code == 200:
            data_2021 = response_2021.json()
            if len(data_2021) > 1 and data_2021[1][0]:
                demographics['population_2021'] = int(data_2021[1][0])
        
        time.sleep(0.1)
        
        # Get ACS 1-Year 2022
        url_2022 = "https://api.census.gov/data/2022/acs/acs1"
        params_2022 = {
            'get': 'B01003_001E,NAME',
            'for': f'place:{place_fips}',
            'in': 'state:48'
        }
        
        response_2022 = requests.get(url_2022, params=params_2022, timeout=15)
        if response_2022.status_code == 200:
            data_2022 = response_2022.json()
            if len(data_2022) > 1 and data_2022[1][0]:
                demographics['population_2022'] = int(data_2022[1][0])
                # Use 2022 as proxy for 2023
                demographics['population_2023'] = int(data_2022[1][0])
        
        # Calculate growth rates
        if demographics['population_2020']:
            if demographics['population_2021']:
                growth = ((demographics['population_2021'] - demographics['population_2020']) / demographics['population_2020']) * 100
                demographics['growth_rate_2021'] = round(growth, 2)
            
            if demographics['population_2022']:
                growth = ((demographics['population_2022'] - demographics['population_2020']) / demographics['population_2020']) * 100
                demographics['growth_rate_2022'] = round(growth, 2)
        
        time.sleep(0.1)
        
    except Exception as e:
        pass
    
    return demographics

def main():
    print("="*70)
    print("FAST DEMOGRAPHICS UPDATE - ACS 1-YEAR 2021 & 2022")
    print("="*70)
    
    # Load existing towns from Excel
    excel_file = "texas_gym_analysis.xlsx"
    if not os.path.exists(excel_file):
        print("\nERROR: texas_gym_analysis.xlsx not found!")
        return
    
    print(f"\nReading towns from {excel_file}...")
    df = pd.read_excel(excel_file, sheet_name='towns_summary')
    
    towns = []
    for _, row in df.iterrows():
        fips_raw = row.get('census_fips', '')
        if fips_raw and str(fips_raw) != 'nan':
            # Convert to integer first, then format as 5-digit string with leading zeros
            try:
                fips_int = int(fips_raw)
                place_fips = f"{fips_int:05d}"  # Format as 5 digits with leading zeros
                towns.append({
                    'name': row.get('town_name', 'Unknown'),
                    'fips': place_fips
                })
            except (ValueError, TypeError):
                continue
    
    print(f"Found {len(towns)} towns to update")
    
    # Create output directory
    os.makedirs("raw/cache/demographics", exist_ok=True)
    
    print("\n" + "="*70)
    print("FETCHING DATA (This will take ~10-15 minutes)")
    print("="*70)
    
    results = []
    success_count = 0
    partial_count = 0
    fail_count = 0
    
    start_time = time.time()
    
    for i, town in enumerate(towns, 1):
        town_name = town['name']
        town_fips = town['fips']
        
        # Progress indicator
        if i % 10 == 0:
            elapsed = time.time() - start_time
            rate = i / elapsed
            remaining = (len(towns) - i) / rate
            print(f"\n[{i}/{len(towns)}] Progress: {(i/len(towns))*100:.1f}% | ETA: {remaining/60:.1f} min")
        
        # Fetch demographics
        demographics = fetch_demographics_fast(town_fips, town_name)
        
        has_2021 = demographics['population_2021'] is not None
        has_2022 = demographics['population_2022'] is not None
        
        if has_2021 and has_2022:
            status = "+"
            success_count += 1
        elif has_2021 or has_2022:
            status = "~"
            partial_count += 1
        else:
            status = "X"
            fail_count += 1
        
        # Save to cache
        cache_file = f"raw/cache/demographics/demographics_{town_fips}.json"
        with open(cache_file, 'w') as f:
            json.dump(demographics, f, indent=2)
        
        results.append({
            'town': town_name,
            'fips': town_fips,
            'pop_2020': demographics['population_2020'],
            'pop_2021': demographics['population_2021'],
            'pop_2022': demographics['population_2022'],
            'growth_2021': demographics['growth_rate_2021'],
            'growth_2022': demographics['growth_rate_2022'],
            'status': status
        })
        
        # Show sample
        if i <= 5 or (i % 50 == 0):
            print(f"{status} {town_name}: 2020={demographics['population_2020']} | 2021={demographics['population_2021']} | 2022={demographics['population_2022']}")
    
    elapsed_total = time.time() - start_time
    
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Total cities: {len(towns)}")
    print(f"  + Success (2021+2022): {success_count}")
    print(f"  ~ Partial (some years): {partial_count}")
    print(f"  X Failed (no data): {fail_count}")
    print(f"\nTime taken: {elapsed_total/60:.1f} minutes")
    print(f"Rate: {len(towns)/elapsed_total:.1f} cities/second")
    
    # Save results to CSV
    results_df = pd.DataFrame(results)
    results_df.to_csv("demographics_update_results.csv", index=False)
    print(f"\nDetailed results saved to: demographics_update_results.csv")
    
    print("\n" + "="*70)
    print("NEXT STEP")
    print("="*70)
    print("Run: python re_export_with_demographics.py")
    print("This will re-export the Excel file with the new 2021-2022 data.")

if __name__ == "__main__":
    main()


