import pandas as pd

gyms = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')

rio_gyms = gyms[gyms['analyzed_from_city'].str.contains('Rio Grande', case=False, na=False)]
print(f"Total gyms found by Rio Grande City search: {len(rio_gyms)}")

san_diego_in_rio = rio_gyms[rio_gyms['actual_city'].str.contains('San Diego', case=False, na=False)]
print(f"\nOf these, with 'San Diego' in actual_city: {len(san_diego_in_rio)}")

if len(san_diego_in_rio) > 0:
    print("\nThese gyms:")
    for _, g in san_diego_in_rio.iterrows():
        print(f"\n  Gym: {g['gym_name']}")
        print(f"  Address: {g['address']}")
        print(f"  Coordinates: {g['lat']}, {g['lon']}")
        print(f"  Actual City: {g['actual_city']}")
        print(f"  Analyzed From: {g['analyzed_from_city']}")
else:
    print("\nNo gyms with San Diego in actual_city!")
    print("\nActual cities in Rio Grande gyms:")
    print(rio_gyms['actual_city'].value_counts().head(10))

