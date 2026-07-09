import pandas as pd

df = pd.read_csv('output/raw_extracted_data.csv')
print('Total rows:', len(df))
print('File names:', df['file_name'].tolist())
for i, row in df.iterrows():
    print(f'Row {i}: {row["file_name"]} - Text: {row["text_length"]} chars')
