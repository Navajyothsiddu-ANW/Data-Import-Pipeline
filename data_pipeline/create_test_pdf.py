"""
Create a test PDF with extractable text for demonstration
"""

import pandas as pd
from pathlib import Path

# Create sample data with fields that match template
sample_data = {
    'INVOICE DATE': ['2025-01-15', '2025-01-20', '2025-01-25'],
    'DUE DATE': ['2025-02-15', '2025-02-20', '2025-02-25'],
    'Invoice No': ['INV-001', 'INV-002', 'INV-003'],
    'Invoice Amount': ['1500.00', '2500.00', '1800.00'],
    'company name': ['ABC Corporation', 'XYZ LLC', 'Global Tech'],
    'customer name': ['John Smith', 'Jane Doe', 'Bob Johnson'],
    'Description': ['Consulting Services', 'Web Development', 'Mobile App'],
    'COMPANY': ['ABC Corporation', 'XYZ LLC', 'Global Tech'],
    'CUSTOMER_NAME': ['John Smith', 'Jane Doe', 'Bob Johnson']
}

# Create DataFrame and save as CSV (which can be processed)
df = pd.DataFrame(sample_data)
output_path = Path('raw_files/test_invoice_data.csv')
df.to_csv(output_path, index=False)

print(f"✅ Created test data file: {output_path}")
print(f"📊 Records: {len(df)}")
print(f"📄 Columns: {list(df.columns)}")

# Also create a simple text file for testing
text_content = """
Invoice Date: 2025-01-15
Due Date: 2025-02-15
Invoice No: INV-001
Invoice Amount: 1500.00
Company: ABC Corporation
Customer: John Smith
Description: Consulting Services
"""

text_path = Path('raw_files/test_invoice.txt')
with open(text_path, 'w') as f:
    f.write(text_content)

print(f"✅ Created test text file: {text_path}")
print("\n🎯 Now you can test the pipeline with extractable data!")
