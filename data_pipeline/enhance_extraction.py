"""
Enhanced extraction to capture all template fields
"""

import pandas as pd
import re
from modules.field_detector import FieldDetector

def enhance_raw_data_with_template_fields():
    """Enhance raw data to include missing template fields"""
    
    # Read current raw data
    df = pd.read_csv('output/raw_extracted_data.csv')
    
    # Template fields that are missing
    missing_fields = [
        'ACCOUNT NUMBER', 'CUSTOMER ID', 'CONTRACT NO', 'PAYMENT TERM', 
        'OUTSTANDING AMOUNT', 'NUMBER OF INSTALLMENTS', 'INSTALLMENT START DATE', 
        'INSTALLMENT FREQUENCY', 'DEBTOR PAYMENT MODE', 'SETTLEMENT AMOUNT', 
        'INVOICE PAYMENT LINK', 'FIRSTNAME', 'LASTNAME', 'EMAIL', 
        'CONTACT PHONENUMBER', 'COUNTRY', 'CITY', 'ADDRESS', 'MOBILE_NO', 
        'CONTACT_PERSON', 'NATIONALITY', 'TRADING_LICENSE'
    ]
    
    # Initialize field detector
    detector = FieldDetector()
    
    print("=== ENHANCING RAW DATA WITH TEMPLATE FIELDS ===")
    print(f"Current rows: {len(df)}")
    print(f"Missing template fields: {len(missing_fields)}")
    print()
    
    # Process each row to extract missing fields
    for idx, row in df.iterrows():
        print(f"Processing row {idx + 1}: {row['file_name']}")
        
        # Get extracted text
        text = str(row.get('extracted_text', ''))
        
        # Extract fields using field detector
        detected_fields = detector.detect_fields(text)
        
        if 'fields' in detected_fields:
            extracted = detected_fields['fields']
            print(f"  Extracted {len(extracted)} fields: {list(extracted.keys())}")
            
            # Add extracted fields to row with template-compatible names
            for field_name, field_value in extracted.items():
                # Map detected field names to template field names
                template_field = map_to_template_field(field_name)
                if template_field in missing_fields:
                    df.at[idx, template_field] = field_value
                    print(f"    ✅ {template_field}: {field_value}")
        
        print()
    
    # Save enhanced data
    df.to_csv('output/raw_extracted_data_enhanced.csv', index=False)
    print("✅ Enhanced raw data saved to: output/raw_extracted_data_enhanced.csv")
    
    # Show results
    print(f"Final columns: {len(df.columns)}")
    template_columns = pd.read_csv('template/import_template.csv').columns.tolist()
    available = [col for col in template_columns if col in df.columns]
    print(f"Template fields now available: {len(available)}")
    print(f"Available fields: {available}")

def map_to_template_field(detected_field):
    """Map detected field names to template field names"""
    mapping = {
        'account number': 'ACCOUNT NUMBER',
        'customer account': 'CUSTOMER ID',
        'contract': 'CONTRACT NO',
        'payment term': 'PAYMENT TERM',
        'total amount': 'OUTSTANDING AMOUNT',
        'installments': 'NUMBER OF INSTALLMENTS',
        'payment mode': 'DEBTOR PAYMENT MODE',
        'payment link': 'INVOICE PAYMENT LINK',
        'first name': 'FIRSTNAME',
        'last name': 'LASTNAME',
        'email': 'EMAIL',
        'phone': 'CONTACT PHONENUMBER',
        'mobile': 'MOBILE_NO',
        'country': 'COUNTRY',
        'city': 'CITY',
        'address': 'ADDRESS',
        'contact person': 'CONTACT_PERSON',
        'nationality': 'NATIONALITY',
        'license': 'TRADING LICENSE'
    }
    
    # Try exact match first
    if detected_field.upper() in mapping:
        return mapping[detected_field.upper()]
    
    # Try partial match
    for key, value in mapping.items():
        if key.lower() in detected_field.lower():
            return value
    
    return detected_field.upper()

if __name__ == "__main__":
    enhance_raw_data_with_template_fields()
