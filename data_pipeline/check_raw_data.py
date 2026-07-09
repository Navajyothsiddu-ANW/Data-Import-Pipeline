import pandas as pd

print('=== ACTUAL RAW DATA ANALYSIS ===')
df = pd.read_csv('output/raw_extracted_data.csv')
print(f'Raw data shape: {df.shape}')
print(f'Raw data columns: {list(df.columns)}')
print()

print('Sample data from each file:')
for idx, row in df.iterrows():
    print(f'\nFile {idx+1}: {row["file_name"]}')
    print(f'  Text length: {row["text_length"]}')
    print(f'  Has tables: {row["tables_count"]}')
    if pd.notna(row.get('extracted_text')):
        print(f'  Extracted text preview: {str(row["extracted_text"])[:200]}...')
    else:
        print('  No extracted text')
    
    # Show table data
    for col in df.columns:
        if col.startswith('table_0_') and pd.notna(row[col]):
            print(f'  {col}: {row[col]}')
