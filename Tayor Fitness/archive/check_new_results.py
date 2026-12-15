import pandas as pd

df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

print("="*80)
print("CHECKING NEW ANALYSIS RESULTS")
print("="*80)

print(f"\nTotal cities analyzed: {len(df)}")

# Check San Diego
san_diego = df[df['town_name'].str.contains('San Diego', case=False, na=False)]
if len(san_diego) > 0:
    sd = san_diego.iloc[0]
    print(f"\nSan Diego city:")
    print(f"  Coordinates: {sd['lat']:.4f}, {sd['lon']:.4f}")
    print(f"  Expected: ~27.76, -98.24")
    print(f"  Gyms: {sd.get('num_all_gyms', 'N/A')}")
else:
    print("\nSan Diego: NOT IN DATASET")

# Check Nocona
nocona = df[df['town_name'].str.contains('Nocona', case=False, na=False)]
if len(nocona) > 0:
    noc = nocona.iloc[0]
    print(f"\nNocona city:")
    print(f"  Coordinates: {noc['lat']:.4f}, {noc['lon']:.4f}")
    print(f"  Expected: ~33.79, -97.73 (North Texas)")
    print(f"  Coast distance: {noc.get('straight_line_miles_to_coast', 'N/A')} miles")
    print(f"  Status: {'EXCLUDED (too close)' if noc.get('straight_line_miles_to_coast', 999) < 60 else 'INCLUDED'}")
else:
    print("\nNocona: NOT IN DATASET (likely excluded for coast)")

# Check Alpine
alpine = df[df['town_name'].str.contains('Alpine city', case=False, na=False)]
if len(alpine) > 0:
    alp = alpine.iloc[0]
    print(f"\nAlpine city:")
    print(f"  Coordinates: {alp['lat']:.4f}, {alp['lon']:.4f}")
    print(f"  Expected: ~30.36, -103.66 (West Texas)")
    print(f"  Gyms: {alp.get('num_all_gyms', 'N/A')}")
else:
    print("\nAlpine: NOT IN DATASET")

# Check Rio Grande City
rio_grande = df[df['town_name'].str.contains('Rio Grande', case=False, na=False)]
if len(rio_grande) > 0:
    rio = rio_grande.iloc[0]
    print(f"\nRio Grande City:")
    print(f"  Coordinates: {rio['lat']:.4f}, {rio['lon']:.4f}")
    print(f"  Gyms: {rio.get('num_all_gyms', 'N/A')}")

print("\n" + "="*80)
print("CHECKING IF CACHE WAS USED")
print("="*80)

# Load gyms to see if they changed
gyms_df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='gyms')
print(f"\nTotal gyms in new file: {len(gyms_df)}")

# Check if San Diego gyms are now actually in San Diego
if len(san_diego) > 0:
    sd_gyms = gyms_df[gyms_df['analyzed_from_city'].str.contains('San Diego', case=False, na=False)]
    print(f"\nSan Diego city analyzed gyms: {len(sd_gyms)}")
    
    if len(sd_gyms) > 0:
        print("\nActual cities of these gyms:")
        print(sd_gyms['actual_city'].value_counts().head(10))

