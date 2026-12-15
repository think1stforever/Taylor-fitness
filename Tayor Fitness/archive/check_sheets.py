import pandas as pd
xl = pd.ExcelFile('texas_gym_analysis.xlsx')
print('Available sheets:')
for sheet in xl.sheet_names:
    print(f'  - {sheet}')

