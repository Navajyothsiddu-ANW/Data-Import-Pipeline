"""
PDF Diagnostic Tool
Analyzes PDF structure to identify extraction issues
"""

import fitz  # PyMuPDF
import pdfplumber
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def diagnose_pdf(pdf_path: str):
    """Diagnose PDF structure and content"""
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        print(f"❌ PDF file not found: {pdf_path}")
        return
    
    print(f"🔍 Diagnosing PDF: {pdf_path}")
    print("=" * 50)
    
    # Check with PyMuPDF
    try:
        print("\n📄 PyMuPDF Analysis:")
        doc = fitz.open(str(pdf_path))
        
        print(f"   Pages: {doc.page_count}")
        print(f"   Metadata: {doc.metadata}")
        
        for page_num in range(min(doc.page_count, 3)):  # Check first 3 pages
            page = doc.load_page(page_num)
            
            # Check if page has text
            text = page.get_text()
            print(f"   Page {page_num + 1}: {len(text)} characters")
            
            if text.strip():
                print(f"   Sample text: {repr(text[:100])}")
            else:
                print(f"   ❌ No text found")
            
            # Check if page has images
            images = page.get_images()
            print(f"   Images: {len(images)}")
            
            # Check if page is scanned (no text, has images)
            if not text.strip() and images:
                print(f"   🔍 This appears to be a SCANNED PDF page")
            
            # Try to extract as image
            try:
                pix = page.get_pixmap()
                print(f"   Renderable: Yes ({pix.width}x{pix.height})")
            except:
                print(f"   Renderable: No")
        
        doc.close()
        
    except Exception as e:
        print(f"   ❌ PyMuPDF failed: {str(e)}")
    
    # Check with pdfplumber
    try:
        print("\n📄 pdfplumber Analysis:")
        with pdfplumber.open(pdf_path) as pdf:
            print(f"   Pages: {len(pdf.pages)}")
            
            for page_num in range(min(len(pdf.pages), 3)):  # Check first 3 pages
                page = pdf.pages[page_num]
                
                # Check text
                text = page.extract_text()
                print(f"   Page {page_num + 1}: {len(text) if text else 0} characters")
                
                if text and text.strip():
                    print(f"   Sample text: {repr(text[:100])}")
                else:
                    print(f"   ❌ No text found")
                
                # Check characters
                chars = page.chars
                print(f"   Characters: {len(chars)}")
                
                # Check tables
                tables = page.extract_tables()
                print(f"   Tables: {len(tables)}")
                
                # Check if scanned
                if not text.strip() and not chars and not tables:
                    print(f"   🔍 This appears to be a SCANNED PDF page")
    
    except Exception as e:
        print(f"   ❌ pdfplumber failed: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🎯 DIAGNOSIS COMPLETE")

if __name__ == "__main__":
    diagnose_pdf("raw_files/RD Screeny-2 nos Tax invoice and delivery nokte.pdf")
