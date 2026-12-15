import pandas as pd

gyms_df = pd.read_excel('texas_gym_analysis_60mi_coast.xlsx', sheet_name='gyms')
print("Gym sheet columns:")
for i, col in enumerate(gyms_df.columns, 1):
    print(f"  {i}. {col}")

print(f"\nTotal: {len(gyms_df.columns)} columns")
print(f"Total gyms: {len(gyms_df)}")

# Show sample data
print("\nFirst gym sample:")
print(gyms_df.iloc[0].to_dict())

