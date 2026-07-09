"""
Fix field detector to extract template-compatible fields
"""

# Read current field detector
with open('modules/field_detector.py', 'r') as f:
    content = f.read()

# Add template-compatible field patterns
template_patterns = """
    # Add these patterns to field_patterns dict
    'invoice no': [
        r'invoice\\s*no:?\s*([A-Z0-9-]+)',
        r'inv\\s*no:?\s*([A-Z0-9-]+)',
        r'\\bno[:]?\\s*([0-9]{1,3})',
    ],
    'invoice amount': [
        r'invoice\\s*amount:?\s*\\$?\\s*([0-9.,]+)',
        r'invoice\\s*total:?\s*\\$?\\s*([0-9.,]+)',
        r'\\$?\\s*([0-9.,]+)',
    ],
    'invoice date': [
        r'invoice\\s*date:?\s*([0-9]{1,2}[/-][0-9]{1,2})\\b',
        r'\\b(?:0?[1-9]|1[0-2])[/-]\\d{1,2}[/-]\\d{1,2})\\b',
        r'\\b\\d{1,2}[/-]\\d{1,2}[/-]\\d{1,2})\\b',
    ],
    'due date': [
        r'due\\s*date:?\s*([0-9]{1,2}[/-][0-9]{1,2})\\b',
        r'\\b(?:0?[1-9]|1[0-2])[/-]\\d{1,2}[/-]\\d{1,2})\\b',
        r'\\b\\d{1,2}[/-]\\d{1,2}[/-]\\d{1,2})\\b',
    ],
    'company': [
        r'company\\s*name:?\s*([A-Za-z\\s&]+)',
        r'organization:?\s*([A-Za-z\\s&]+)',
        r'business\\s*name:?\s*([A-Za-z\\s&]+)',
    ],
"""

print("Copy the content below and replace the field_patterns dict in field_detector.py")
print("Add these new patterns to handle template-compatible field extraction")
print()
