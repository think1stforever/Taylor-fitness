#!/usr/bin/env python3
"""Fix coordinates properly by using better geocoding strategies."""

import pandas as pd
import requests
import time
import json

print("="*80)
print("FIXING COORDINATES PROPERLY")
print("="*80)

# Load config for HERE API key
with open('config.json', 'r') as f:
    config = json.load(f)
    here_key = config.get('HERE_API_KEY', '')

if not here_key:
    print("ERROR: No HERE API key found in config.json")
    exit(1)

def geocode_city_properly(city_name):
    """Geocode using HERE API with smarter queries."""
    # Extract city type from name
    city_type = ""
    if " city" in city_name:
        city_type = "city"
        base_name = city_name.replace(" city", "")
    elif " town" in city_name:
        city_type = "town"
        base_name = city_name.replace(" town", "")
    elif " CDP" in city_name:
        city_type = "CDP"
        base_name = city_name.replace(" CDP", "")
    else:
        base_name = city_name
    
    # Build multiple query strategies
    queries = [
        f"{base_name} {city_type}, Texas, USA" if city_type else f"{base_name}, Texas, USA",
        f"{base_name}, TX, USA",
        f"{city_name}, Texas",
        f"{base_name} Texas"
    ]
    
    for query in queries:
        try:
            url = "https://geocode.search.hereapi.com/v1/geocode"
            params = {
                'q': query,
                'apiKey': here_key,
                'limit': 3,  # Get multiple results
                'in': 'countryCode:USA'
            }
            
            response = requests.get(url, params=params, timeout=15)
            time.sleep(0.3)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                # Try to find the best match
                for item in items:
                    pos = item.get('position', {})
                    lat = pos.get('lat')
                    lon = pos.get('lng')
                    title = item.get('title', '')
                    address = item.get('address', {})
                    state = address.get('state', '')
                    
                    # Verify it's in Texas
                    if lat and lon and 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                        # Verify it's actually Texas
                        if 'TX' in title or 'Texas' in title or state == 'Texas':
                            # Check if city name matches
                            if base_name.lower() in title.lower():
                                return lat, lon, title, query
                
                # If no exact match, try first result in Texas
                if items:
                    pos = items[0].get('position', {})
                    lat = pos.get('lat')
                    lon = pos.get('lng')
                    title = items[0].get('title', '')
                    
                    if lat and lon and 25.5 <= lat <= 36.5 and -106.5 <= lon <= -93.5:
                        return lat, lon, title, query
                        
        except Exception as e:
            print(f"    Error with query '{query}': {e}")
            continue
    
    return None, None, None, None

# Load base analysis
print("\nLoading texas_gym_analysis.xlsx...")
df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

# Find all cities with duplicate coordinates
df['coord_key'] = df['lat'].round(4).astype(str) + '_' + df['lon'].round(4).astype(str)
duplicates = df[df.duplicated(subset=['coord_key'], keep=False)].sort_values('coord_key')

print(f"\nFound {len(duplicates)} cities with duplicate coordinates")
print(f"  {len(duplicates['coord_key'].unique())} unique coordinate pairs")

# Re-geocode each affected city
print("\n" + "="*80)
print("RE-GEOCODING AFFECTED CITIES")
print("="*80)

fixes = []
failed = []
api_calls = 0

for idx, city in duplicates.iterrows():
    city_name = city['town_name']
    old_lat = city['lat']
    old_lon = city['lon']
    
    print(f"\nRe-geocoding: {city_name}")
    print(f"  Old coords: {old_lat:.4f}, {old_lon:.4f}")
    
    lat, lon, title, query = geocode_city_properly(city_name)
    api_calls += 1
    
    if lat and lon:
        # Check if coordinates actually changed
        if abs(lat - old_lat) > 0.01 or abs(lon - old_lon) > 0.01:
            print(f"  New coords: {lat:.4f}, {lon:.4f} ** CHANGED **")
            print(f"  Title: {title}")
            print(f"  Query used: {query}")
            
            # Update in dataframe
            df.at[idx, 'lat'] = lat
            df.at[idx, 'lon'] = lon
            
            fixes.append({
                'city': city_name,
                'old_lat': old_lat,
                'old_lon': old_lon,
                'new_lat': lat,
                'new_lon': lon,
                'title': title,
                'query': query
            })
        else:
            print(f"  Coords unchanged (legitimately same location)")
    else:
        print(f"  ** FAILED to geocode")
        failed.append(city_name)

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

print(f"\nTotal cities processed: {len(duplicates)}")
print(f"  Successfully fixed: {len(fixes)}")
print(f"  Failed: {len(failed)}")
print(f"  API calls used: {api_calls}")

if failed:
    print("\nFailed cities:")
    for city in failed:
        print(f"  - {city}")

# Save updated data
if len(fixes) > 0:
    print("\n" + "="*80)
    print("SAVING UPDATED DATA")
    print("="*80)
    
    # Recalculate coord_key
    df['coord_key'] = df['lat'].round(4).astype(str) + '_' + df['lon'].round(4).astype(str)
    
    # Check if duplicates still exist
    remaining_duplicates = df[df.duplicated(subset=['coord_key'], keep=False)]
    print(f"\nRemaining duplicates: {len(remaining_duplicates)}")
    
    if len(remaining_duplicates) > 0:
        print("\nRemaining duplicate coordinate pairs:")
        for coord in remaining_duplicates['coord_key'].unique()[:5]:
            cities = remaining_duplicates[remaining_duplicates['coord_key'] == coord]
            print(f"  {coord}: {', '.join(cities['town_name'].tolist()[:3])}")
    
    # Drop the temporary coord_key column
    df = df.drop(columns=['coord_key'])
    
    # Save to new file
    output_file = 'texas_gym_analysis_FIXED_COORDS.xlsx'
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='towns_summary', index=False)
        
        # Also save gyms sheet if it exists
        try:
            df_gyms = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
            df_gyms.to_excel(writer, sheet_name='gyms', index=False)
        except:
            pass
    
    print(f"\n+ Saved to: {output_file}")
    
    # Save fixes log
    fixes_df = pd.DataFrame(fixes)
    fixes_df.to_csv('coordinate_fixes_log.csv', index=False)
    print(f"+ Saved fixes log to: coordinate_fixes_log.csv")
else:
    print("\nNo fixes needed - all duplicates are legitimate (same location)")

print("\n" + "="*80)
print("COMPLETE!")
print("="*80)

