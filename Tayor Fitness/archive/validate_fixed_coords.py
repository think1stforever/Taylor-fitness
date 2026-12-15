import pandas as pd

df = pd.read_excel('texas_gym_analysis_FIXED_COORDS.xlsx', sheet_name='towns_summary')

print("="*80)
print("VALIDATING FIXED COORDINATES")
print("="*80)

# Check San Diego
san_diego = df[df['town_name'].str.contains('San Diego', case=False, na=False)]
if len(san_diego) > 0:
    sd = san_diego.iloc[0]
    print(f"\nSan Diego city:")
    print(f"  Coordinates: {sd['lat']:.4f}, {sd['lon']:.4f}")
    print(f"  Expected: ~27.76, -98.24")
    
    # Check distance from expected
    from math import radians, cos, sin, asin, sqrt
    lat1, lon1 = sd['lat'], sd['lon']
    lat2, lon2 = 27.76, -98.24
    
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    distance = 3959 * c
    
    if distance < 5:
        print(f"  + CORRECT! (within {distance:.1f} miles)")
    else:
        print(f"  X Still wrong ({distance:.1f} miles from expected)")

# Check Alpine
alpine = df[df['town_name'].str.contains('Alpine city', case=False, na=False)]
if len(alpine) > 0:
    alp = alpine.iloc[0]
    print(f"\nAlpine city:")
    print(f"  Coordinates: {alp['lat']:.4f}, {alp['lon']:.4f}")
    print(f"  Expected: ~30.36, -103.66 (West Texas)")
    
    lat1, lon1 = alp['lat'], alp['lon']
    lat2, lon2 = 30.36, -103.66
    
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    distance = 3959 * c
    
    if distance < 5:
        print(f"  + CORRECT! (within {distance:.1f} miles)")
    else:
        print(f"  X Still wrong ({distance:.1f} miles from expected)")

print("\n" + "="*80)
print("File ready: texas_gym_analysis_FIXED_COORDS.xlsx")
print("="*80)

