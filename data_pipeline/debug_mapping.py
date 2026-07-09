import pandas as pd
from modules.template_builder import TemplateBuilder

print("=== DEBUGGING TEMPLATE MAPPING ===")
print()

# Read template
template_builder = TemplateBuilder()
template_columns = template_builder.read_template_dynamically('template/import_template.csv')
print(f"Template columns ({len(template_columns)}): {template_columns}")
print()

# Read raw data
raw_df = pd.read_csv('output/raw_extracted_data.csv')
print(f"Raw data columns ({len(raw_df.columns)}): {list(raw_df.columns)}")
print()

# Test matching logic
available_template_columns = []
for template_col in template_columns:
    # Direct match first
    if template_col in raw_df.columns:
        available_template_columns.append(template_col)
        print(f"✅ Direct match: '{template_col}'")
    else:
        # Try fuzzy matching for similar column names
        for raw_col in raw_df.columns:
            # Remove table_0_ prefix for comparison
            clean_raw_col = raw_col.replace('table_0_', '').replace('table_1_', '').replace('table_2_', '')
            if clean_raw_col == template_col:
                print(f"✅ Fuzzy match: '{raw_col}' → '{template_col}'")
                available_template_columns.append(template_col)
                break
            # Try case-insensitive matching
            elif clean_raw_col.lower() == template_col.lower():
                print(f"✅ Case-insensitive match: '{raw_col}' → '{template_col}'")
                available_template_columns.append(template_col)
                break

print(f"\n📋 Matched columns ({len(available_template_columns)}): {available_template_columns}")

# Show which template columns are missing
missing_columns = [col for col in template_columns if col not in available_template_columns]
print(f"\n❌ Missing columns ({len(missing_columns)}): {missing_columns}")

print("\n=== ANALYSIS ===")
print("🔍 The issue is that your CSV data only contains these fields:")
print("   - INVOICE DATE, DUE DATE, Invoice No, Invoice Amount, company name, customer name")
print("🔍 But your template expects many more fields like:")
print("   - ACCOUNT NUMBER, CUSTOMER ID, CONTRACT NO, PAYMENT TERM, etc.")
print("🔍 These fields don't exist in your source data, so they can't be mapped!")
print("\n💡 SOLUTION: The system needs to extract these additional fields from your documents")
