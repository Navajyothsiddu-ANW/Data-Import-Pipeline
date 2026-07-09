import pandas as pd
from modules.field_detector import FieldDetector

# Read your CSV data
df = pd.read_csv('output/raw_extracted_data.csv')
print("CSV Columns:", list(df.columns))
print("Sample data:")
for i, row in df.iterrows():
    print(f"Row {i}: {dict(row)}")

# Test field detection on CSV data
detector = FieldDetector()
text_sample = "2025-01-15 2025-02-15 INV-001 1500.00 ABC Corporation John Smith Consulting Services"

print("\n=== FIELD DETECTION TEST ===")
fields = detector.detect_fields(text_sample)
print("Detected fields:", fields)
