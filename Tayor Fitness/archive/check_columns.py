import pandas as pd

df = pd.read_excel('texas_gym_analysis.xlsx', sheet_name='towns_summary')

print("All columns in base file:")
for i, col in enumerate(df.columns, 1):
    print(f"  {i}. {col}")

print(f"\nTotal: {len(df.columns)} columns")

