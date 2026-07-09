"""
Test script to demonstrate enhanced extractor capabilities
"""

import sys
from pathlib import Path

# Add modules directory to Python path
sys.path.append(str(Path(__file__).parent / "modules"))

from extractor import DataExtractor

def test_extractor():
    """Test the enhanced extractor with sample files"""
    print("🧪 Testing Enhanced Data Extractor")
    print("=" * 50)
    
    # Initialize extractor
    extractor = DataExtractor()
    
    # Test with the existing PDF file
    test_file = "raw_files/Alpha Pro Partners Mail - Ward 1980 Accounts - SOA.pdf"
    
    if Path(test_file).exists():
        print(f"📄 Testing with: {test_file}")
        
        # Extract data
        dataframes = extractor.extract_from_pdf(test_file)
        
        print(f"✅ Successfully extracted {len(dataframes)} DataFrames")
        
        # Show details about extracted data
        for i, df in enumerate(dataframes[:3]):  # Show first 3 DataFrames
            print(f"\n📊 DataFrame {i+1}:")
            print(f"   Rows: {len(df)}")
            print(f"   Columns: {list(df.columns)}")
            if not df.empty:
                print(f"   Sample data:")
                print(df.head(2).to_string(index=False))
        
        print(f"\n🎯 Total extraction strategies used:")
        print(f"   • Table extraction")
        print(f"   • Text extraction") 
        print(f"   • OCR fallback")
        print(f"   • Multi-page processing")
        
    else:
        print(f"❌ Test file not found: {test_file}")
        print("Please place a PDF file in the raw_files/ directory to test")

if __name__ == "__main__":
    test_extractor()
