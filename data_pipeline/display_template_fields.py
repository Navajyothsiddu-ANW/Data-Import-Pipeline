"""
Display all fields in the template without changing any pipeline code
"""

import pandas as pd

def display_all_template_fields():
    """Display all template fields and current data status"""
    
    print("=== TEMPLATE FIELDS DISPLAY ===")
    print()
    
    # Read template
    template_df = pd.read_csv('template/import_template.csv')
    template_fields = template_df.columns.tolist()
    
    print(f"📋 Template contains {len(template_fields)} fields:")
    for i, field in enumerate(template_fields, 1):
        print(f"  {i:2d}. {field}")
    
    print()
    
    # Read current raw data
    try:
        raw_df = pd.read_csv('output/raw_extracted_data.csv')
        print(f"📊 Raw data has {len(raw_df.columns)} columns:")
        
        # Show which template fields have matching data
        available_fields = []
        for field in template_fields:
            # Check for exact match
            if field in raw_df.columns:
                available_fields.append(field)
                continue
            
            # Check for fuzzy match (remove table_0_ prefix)
            for raw_col in raw_df.columns:
                clean_raw_col = raw_col.replace('table_0_', '').replace('table_1_', '').replace('table_2_', '')
                if clean_raw_col == field:
                    available_fields.append(field)
                    break
                elif clean_raw_col.lower() == field.lower():
                    available_fields.append(field)
                    break
        
        missing_fields = [f for f in template_fields if f not in available_fields]
        
        print(f"✅ Available in data: {len(available_fields)} fields")
        for field in available_fields:
            print(f"    ✓ {field}")
        
        print(f"❌ Missing from data: {len(missing_fields)} fields")
        for field in missing_fields:
            print(f"    ✗ {field}")
            
    except Exception as e:
        print(f"❌ Error reading raw data: {e}")
    
    print()
    
    # Read enhanced data if available
    try:
        enhanced_df = pd.read_csv('output/raw_extracted_data_enhanced.csv')
        print(f"🚀 Enhanced data has {len(enhanced_df.columns)} columns:")
        
        # Show enhanced template field coverage
        enhanced_available = []
        for field in template_fields:
            if field in enhanced_df.columns:
                enhanced_available.append(field)
        
        enhanced_missing = [f for f in template_fields if f not in enhanced_available]
        
        print(f"✅ Enhanced available: {len(enhanced_available)} fields")
        for field in enhanced_available:
            print(f"    ✓ {field}")
        
        print(f"❌ Still missing: {len(enhanced_missing)} fields")
        for field in enhanced_missing:
            print(f"    ✗ {field}")
            
    except Exception as e:
        print(f"❌ No enhanced data found: {e}")
    
    print()
    print("=== SUMMARY ===")
    print("📋 Template defines the structure for your business data")
    print("🔍 Raw extraction pulls basic fields from documents")
    print("🚀 Enhanced extraction uses AI to find additional fields")
    print("📊 Final mapping combines all available data")
    print("💡 Only fields with actual data are shown in output")

if __name__ == "__main__":
    display_all_template_fields()
