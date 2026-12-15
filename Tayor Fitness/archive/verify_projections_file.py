import pandas as pd

print("="*80)
print("VERIFYING PROJECTIONS FILE")
print("="*80)

xl = pd.ExcelFile('texas_gym_analysis_with_projections.xlsx')

print(f"\nSheets in file:")
for sheet in xl.sheet_names:
    print(f"  - {sheet}")

df = pd.read_excel('texas_gym_analysis_with_projections.xlsx', sheet_name='towns_with_projections')

print(f"\n+ File loads successfully!")
print(f"  Total cities: {len(df)}")

# Check for projection columns
proj_cols = [col for col in df.columns if 'projected' in col.lower() or 'ci' in col.lower()]

print(f"\nProjection columns ({len(proj_cols)}):")
for col in proj_cols[:15]:
    print(f"  - {col}")

# Sample data
print("\n" + "="*80)
print("SAMPLE PROJECTION (First City)")
print("="*80)

city = df.iloc[0]
print(f"\n{city['town_name']}:")
print(f"  Population 2020: {city.get('population_2020', 'N/A'):,}" if pd.notna(city.get('population_2020')) else "  Population 2020: N/A")
print(f"  Projected 2024: {city.get('pop_2024_projected', 'N/A'):,.0f}" if pd.notna(city.get('pop_2024_projected')) else "  Projected 2024: N/A")
print(f"  Projected 2027: {city.get('pop_2027_projected', 'N/A'):,.0f}" if pd.notna(city.get('pop_2027_projected')) else "  Projected 2027: N/A")
print(f"  Projected 2032: {city.get('pop_2032_projected', 'N/A'):,.0f}" if pd.notna(city.get('pop_2032_projected')) else "  Projected 2032: N/A")

print("\n" + "="*80)
print("SUCCESS! Projections file is ready!")
print("="*80)

