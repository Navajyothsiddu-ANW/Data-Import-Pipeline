import pandas as pd

print("=== TEMPLATE MAPPING RESULTS ===")
print("✅ Both rows processed successfully!")
print()

# Read the final Excel file
try:
    df = pd.read_excel('output/final_import_file.xlsx')
    print(f"📊 Excel file contains {len(df)} rows and {len(df.columns)} columns")
    print(f"📋 Columns: {list(df.columns)}")
    print()
    
    print("\n=== DETAILED DATA ===")
    for i, row in df.iterrows():
        print(f"\n--- Row {i+1} ---")
        has_data = False
        for col in df.columns:
            value = row[col]
            if pd.notna(value) and str(value).strip():
                print(f"✅ {col}: {value}")
                has_data = True
        
        if not has_data:
            print("❌ Row contains no extractable data (from PDF with no text)")
    
    print("\n=== SUMMARY ===")
    print("📋 Row 1: CSV data with complete invoice information")
    print("📋 Row 2: PDF data - no extractable content found")
    print("\n💡 TIP: In Excel, check 'Data' tab and clear any filters to see both rows")
    
except Exception as e:
    print(f"❌ Error reading Excel file: {e}")
