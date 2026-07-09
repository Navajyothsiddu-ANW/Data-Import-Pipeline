import pandas as pd

df = pd.read_csv('output/raw_extracted_data.csv')
print('Shape:', df.shape)
print('Files:', df['file_name'].unique())
for i in range(len(df)):
    print(f'Row {i}: {df.iloc[i]["file_name"]} - Has text: {df.iloc[i]["has_text"]} - Tables: {df.iloc[i]["tables_count"]}')
