#!/usr/bin/env python3
"""Find all cities with potentially incorrect geocoding."""

import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return 3959 * c

print("="*80)
print("FINDING ALL GEOCODING ERRORS")
print("="*80)

gyms = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')
towns = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='towns_summary')

print(f"\nAnalyzing {len(towns)} towns...")

# For each town, check if gyms it found match expected location
geocoding_errors = []

for _, town in towns.iterrows():
    town_name = town['town_name']
    town_lat = town['lat']
    town_lon = town['lon']
    
    # Get gyms analyzed from this town
    town_gyms = gyms[gyms['analyzed_from_city'] == town_name]
    
    if len(town_gyms) == 0:
        continue
    
    # Check actual_city values - if many gyms are in a different city, coordinates might be wrong
    actual_cities = town_gyms['actual_city'].value_counts()
    
    if len(actual_cities) > 0:
        # Check if the top actual_city is DIFFERENT from the analyzing city
        top_actual_city = actual_cities.index[0]
        top_actual_count = actual_cities.iloc[0]
        
        # If >50% of gyms are in a different city, that's suspicious
        if top_actual_count / len(town_gyms) > 0.5:
            # Check if the analyzing city name is in the actual city name (or vice versa)
            # This handles cases like "San Diego city" vs "San Diego"
            analyzing_clean = town_name.lower().replace(' city', '').replace(' town', '').replace(' cdp', '')
            actual_clean = str(top_actual_city).lower().replace(' city', '').replace(' town', '').replace(' cdp', '')
            
            if analyzing_clean not in actual_clean and actual_clean not in analyzing_clean:
                geocoding_errors.append({
                    'analyzing_city': town_name,
                    'coords': f"{town_lat:.4f}, {town_lon:.4f}",
                    'total_gyms': len(town_gyms),
                    'top_actual_city': top_actual_city,
                    'gyms_in_other_city': top_actual_count,
                    'pct_wrong': f"{top_actual_count / len(town_gyms) * 100:.1f}%"
                })

if len(geocoding_errors) > 0:
    print("\n" + "="*80)
    print(f"POTENTIAL GEOCODING ERRORS: {len(geocoding_errors)}")
    print("="*80)
    
    errors_df = pd.DataFrame(geocoding_errors)
    errors_df = errors_df.sort_values('gyms_in_other_city', ascending=False)
    
    print(f"\n{'Analyzing City':<30s} {'Top Actual City':<25s} {'Wrong Gyms':>12s} {'%':>6s}")
    print("-"*80)
    
    for _, err in errors_df.head(30).iterrows():
        analyzing = err['analyzing_city'][:28]
        actual = str(err['top_actual_city'])[:23]
        count = f"{err['gyms_in_other_city']}/{err['total_gyms']}"
        pct = err['pct_wrong']
        print(f"{analyzing:<30s} {actual:<25s} {count:>12s} {pct:>6s}")
    
    # Save full report
    errors_df.to_csv('geocoding_errors.csv', index=False)
    print(f"\n\nFull report saved to: geocoding_errors.csv")
    
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    print("""
CRITICAL ISSUE FOUND:
Multiple cities have incorrect geocoding, causing them to search
in the wrong location and attribute gyms to the wrong city.

IMMEDIATE ACTION NEEDED:
1. Re-geocode all cities using a reliable source
2. Verify coordinates match expected city location
3. Re-run analysis with corrected coordinates
4. Compare city name from Census data vs geocoded location

CITIES TO FIX IMMEDIATELY:
- San Diego city (currently at Rio Grande City coordinates)
- Check all cities in the error list above
""")

else:
    print("\nNo obvious geocoding errors detected")
    print("(All cities' gyms match their expected location)")

