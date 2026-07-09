"""
Document Reader Module
Handles reading and extracting content from various document types
"""

import pandas as pd
import pdfplumber
import logging
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import re
from PIL import Image

# OCR imports (with fallback)
try:
    from pdf2image import convert_from_path
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    logger.warning("OCR not available - install pdf2image and pytesseract for OCR support")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentReader:
    """Extract raw content from various document types"""
    
    def __init__(self):
        """Initialize the Document Reader"""
        self.supported_extensions = {
            '.csv': 'csv',
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.png': 'image',
            '.jpg': 'image',
            '.jpeg': 'image',
            '.tiff': 'image',
            '.bmp': 'image'
        }
    
    def read_document(self, file_path: str) -> Dict[str, Any]:
        """
        Read a document and extract content in structured format
        
        Args:
            file_path (str): Path to the document
            
        Returns:
            Dict[str, Any]: Structured document content
        """
        file_path = Path(file_path)
        file_ext = file_path.suffix.lower()
        
        if file_ext not in self.supported_extensions:
            logger.error(f"Unsupported file type: {file_ext}")
            return {"text": "", "tables": [], "file_type": None, "error": f"Unsupported file type: {file_ext}"}
        
        file_type = self.supported_extensions[file_ext]
        logger.info(f"Reading {file_type} document: {file_path.name}")
        
        try:
            if file_type == 'csv':
                return self._read_csv(file_path)
            elif file_type == 'excel':
                return self._read_excel(file_path)
            elif file_type == 'pdf':
                return self._read_pdf(file_path)
            elif file_type == 'docx':
                return self._read_docx(file_path)
            elif file_type == 'image':
                return self._read_image(file_path)
        except Exception as e:
            logger.error(f"Error reading {file_type} document: {str(e)}")
            return {"text": "", "tables": [], "file_type": file_type, "error": str(e)}
        
        return {"text": "", "tables": [], "file_type": file_type, "error": "Unknown error"}
    
    def _read_csv(self, file_path: Path) -> Dict[str, Any]:
        """Read CSV file"""
        dataframes = []
        text_content = []
        
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    if not df.empty:
                        dataframes.append(df)
                        # Extract text from all columns
                        text_content.extend(self._extract_text_from_dataframe(df))
                        logger.info(f"Successfully read CSV with {len(df)} rows using {encoding}")
                        break
                except UnicodeDecodeError:
                    continue
                except Exception as e:
                    logger.warning(f"Error reading CSV with {encoding}: {str(e)}")
                    continue
            else:
                # Fallback
                df = pd.read_csv(file_path, encoding='utf-8', errors='ignore')
                if not df.empty:
                    dataframes.append(df)
                    text_content.extend(self._extract_text_from_dataframe(df))
                
        except Exception as e:
            logger.error(f"Failed to read CSV: {str(e)}")
        
        return {
            "text": " ".join(text_content),
            "tables": dataframes,
            "file_type": "csv",
            "error": None
        }
    
    def _read_excel(self, file_path: Path) -> Tuple[List[pd.DataFrame], List[str]]:
        """Read Excel file"""
        dataframes = []
        text_content = []
        
        try:
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            
            for sheet_name in sheet_names:
                try:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    if not df.empty:
                        dataframes.append(df)
                        text_content.extend(self._extract_text_from_dataframe(df))
                        logger.info(f"Extracted {len(df)} rows from sheet '{sheet_name}'")
                except Exception as e:
                    logger.warning(f"Error reading sheet '{sheet_name}': {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"Failed to read Excel file: {str(e)}")
        
        return dataframes, text_content
    
    def _read_pdf(self, file_path: Path) -> Dict[str, Any]:
        """Read PDF file with enhanced multi-strategy extraction"""
        dataframes = []
        text_content = []
        
        try:
            # Strategy 1: Try PyMuPDF first (most robust)
            try:
                import fitz  # PyMuPDF
                doc = fitz.open(str(file_path))
                total_pages = doc.page_count
                logger.info(f"Processing PDF with {total_pages} pages using PyMuPDF")
                
                for page_num in range(total_pages):
                    page = doc.load_page(page_num)
                    
                    # Extract text
                    page_text = page.get_text()
                    if page_text and page_text.strip():
                        text_content.append(page_text.strip())
                        logger.debug(f"PyMuPDF extracted text from page {page_num + 1}: {len(page_text)} chars")
                    
                    # Extract tables (if any)
                    try:
                        tables = page.find_tables()
                        for table in tables:
                            table_data = table.extract()
                            if table_data and len(table_data) > 1:
                                df = pd.DataFrame(table_data[1:], columns=table_data[0])
                                if not df.empty:
                                    dataframes.append(df)
                                    logger.debug(f"PyMuPDF extracted table from page {page_num + 1}")
                    except:
                        pass  # Table extraction is optional
                
                doc.close()
                
                # If we got good results, return early
                if text_content or dataframes:
                    logger.info(f"PyMuPDF extraction successful: {len(text_content)} text blocks, {len(dataframes)} tables")
                    return {
                        "text": " ".join(text_content),
                        "tables": dataframes,
                        "file_type": "pdf",
                        "error": None
                    }
                    
            except Exception as e:
                logger.warning(f"PyMuPDF extraction failed: {str(e)}")
            
            # Strategy 2: Try pdfplumber with enhanced processing
            try:
                with pdfplumber.open(file_path) as pdf:
                    total_pages = len(pdf.pages)
                    logger.info(f"Processing PDF with {total_pages} pages using pdfplumber")
                    
                    for page_num, page in enumerate(pdf.pages):
                        page_text = ""
                        page_tables = []
                        
                        # Enhanced text extraction
                        try:
                            # Method 1: Standard text extraction
                            extracted_text = page.extract_text()
                            if extracted_text and extracted_text.strip():
                                page_text = extracted_text.strip()
                                logger.debug(f"pdfplumber extracted text from page {page_num + 1}: {len(page_text)} chars")
                            
                            # Method 2: Character-level extraction for difficult PDFs
                            if not page_text:
                                chars = page.chars
                                if chars:
                                    # Group characters by line
                                    lines = {}
                                    for char in chars:
                                        y = char['top']
                                        if y not in lines:
                                            lines[y] = []
                                        lines[y].append(char)
                                    
                                    # Sort lines by Y position and build text
                                    sorted_y = sorted(lines.keys())
                                    for y in sorted_y:
                                        line_chars = sorted(lines[y], key=lambda x: x['x0'])
                                        line_text = "".join([char['text'] for char in line_chars])
                                        page_text += line_text + "\n"
                                    
                                    page_text = page_text.strip()
                                    if page_text:
                                        logger.debug(f"Character-level extraction successful on page {page_num + 1}: {len(page_text)} chars")
                        
                        except Exception as e:
                            logger.debug(f"Text extraction failed on page {page_num + 1}: {str(e)}")
                        
                        # Table extraction
                        try:
                            tables = page.extract_tables()
                            if tables:
                                for table in tables:
                                    if table and len(table) > 1:
                                        df = pd.DataFrame(table[1:], columns=table[0])
                                        if not df.empty:
                                            dataframes.append(df)
                                            page_tables.append(df)
                                            logger.debug(f"pdfplumber extracted table from page {page_num + 1}")
                        except Exception as e:
                            logger.debug(f"Table extraction failed on page {page_num + 1}: {str(e)}")
                        
                        # Add text if found
                        if page_text:
                            text_content.append(page_text)
                        
                        # If no text found, try OCR as last resort
                        if not page_text and not page_tables:
                            logger.info(f"No text/tables found on page {page_num + 1}, trying OCR")
                            ocr_text = self._run_ocr_on_page(file_path, page_num)
                            if ocr_text:
                                text_content.append(ocr_text)
                                logger.info(f"OCR extracted text from page {page_num + 1}: {len(ocr_text)} chars")
                    
                    # Check if we got good results
                    if text_content or dataframes:
                        logger.info(f"pdfplumber extraction successful: {len(text_content)} text blocks, {len(dataframes)} tables")
                        return {
                            "text": " ".join(text_content),
                            "tables": dataframes,
                            "file_type": "pdf",
                            "error": None
                        }
                        
            except Exception as e:
                logger.warning(f"pdfplumber extraction failed: {str(e)}")
            
            # Strategy 3: Last resort - OCR only
            logger.info("Trying OCR-only extraction as last resort")
            try:
                with pdfplumber.open(file_path) as pdf:
                    total_pages = len(pdf.pages)
                    for page_num in range(total_pages):
                        ocr_text = self._run_ocr_on_page(file_path, page_num)
                        if ocr_text:
                            text_content.append(ocr_text)
                            logger.info(f"OCR-only extracted text from page {page_num + 1}: {len(ocr_text)} chars")
                
                if text_content:
                    logger.info(f"OCR-only extraction successful: {len(text_content)} text blocks")
                    return {
                        "text": " ".join(text_content),
                        "tables": dataframes,
                        "file_type": "pdf",
                        "error": None
                    }
                    
            except Exception as e:
                logger.warning(f"OCR-only extraction failed: {str(e)}")
            
            # If all strategies failed
            logger.error("All PDF extraction strategies failed")
            return {
                "text": "",
                "tables": [],
                "file_type": "pdf",
                "error": "No extractable content found in PDF"
            }
            
        except Exception as e:
            logger.error(f"Failed to read PDF: {str(e)}")
            return {
                "text": "",
                "tables": [],
                "file_type": "pdf",
                "error": str(e)
            }
    
    def _read_docx(self, file_path: Path) -> Tuple[List[pd.DataFrame], List[str]]:
        """Read DOCX file"""
        dataframes = []
        text_content = []
        
        try:
            doc = docx.Document(file_path)
            
            # Extract tables
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                
                if len(table_data) > 1:
                    df = pd.DataFrame(table_data[1:], columns=table_data[0])
                    if not df.empty:
                        dataframes.append(df)
                        text_content.extend(self._extract_text_from_dataframe(df))
            
            # Extract paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text.strip())
            
            text_content.extend(paragraphs)
            
        except Exception as e:
            logger.error(f"Failed to read DOCX: {str(e)}")
        
        return dataframes, text_content
    
    def _read_image(self, file_path: Path) -> Tuple[List[pd.DataFrame], List[str]]:
        """Read image file using OCR"""
        dataframes = []
        text_content = []
        
        try:
            image = Image.open(file_path)
            ocr_text = pytesseract.image_to_string(image)
            
            if ocr_text and ocr_text.strip():
                text_content.append(ocr_text.strip())
                logger.info(f"Extracted text from image: {len(ocr_text)} characters")
            
        except Exception as e:
            logger.error(f"Failed to read image: {str(e)}")
        
        return dataframes, text_content
    
    def _run_ocr_on_page(self, file_path: Path, page_num: int) -> str:
        """Run OCR on a specific PDF page with multiple fallback strategies"""
        if not OCR_AVAILABLE:
            logger.warning("OCR not available - skipping OCR on page {page_num + 1}")
            return ""
            
        try:
            # Strategy 1: Try pdf2image with Poppler
            try:
                images = convert_from_path(str(file_path), first_page=page_num + 1, last_page=page_num + 1)
                if images:
                    image = images[0]
                    ocr_text = pytesseract.image_to_string(image)
                    if ocr_text.strip():
                        logger.info(f"OCR successful on page {page_num + 1} using pdf2image")
                        return ocr_text.strip()
            except Exception as e:
                logger.warning(f"pdf2image OCR failed on page {page_num + 1}: {str(e)}")
            
            # Strategy 2: Try direct PDF text extraction with enhanced processing
            try:
                import pdfplumber
                with pdfplumber.open(file_path) as pdf:
                    if page_num < len(pdf.pages):
                        page = pdf.pages[page_num]
                        
                        # Extract text with multiple methods
                        text = ""
                        
                        # Method 1: Standard text extraction
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                        
                        # Method 2: Extract text from tables
                        tables = page.extract_tables()
                        for table in tables:
                            if table:
                                for row in table:
                                    if row:
                                        clean_row = [str(cell) if cell is not None else "" for cell in row]
                                        text += " ".join(clean_row) + "\n"
                        
                        # Method 3: Extract characters individually (for scanned PDFs)
                        if not text.strip():
                            chars = page.chars
                            if chars:
                                # Group characters by line
                                lines = {}
                                for char in chars:
                                    y = char['top']
                                    if y not in lines:
                                        lines[y] = []
                                    lines[y].append(char)
                                
                                # Sort lines by Y position and build text
                                sorted_y = sorted(lines.keys())
                                for y in sorted_y:
                                    line_chars = sorted(lines[y], key=lambda x: x['x0'])
                                    line_text = "".join([char['text'] for char in line_chars])
                                    text += line_text + "\n"
                        
                        if text.strip():
                            logger.info(f"Enhanced PDF text extraction successful on page {page_num + 1}")
                            return text.strip()
                        
            except Exception as e:
                logger.warning(f"Enhanced PDF extraction failed on page {page_num + 1}: {str(e)}")
            
            # Strategy 3: Try PyMuPDF (fitz) if available
            try:
                import fitz  # PyMuPDF
                doc = fitz.open(str(file_path))
                page = doc.load_page(page_num)
                text = page.get_text()
                doc.close()
                
                if text.strip():
                    logger.info(f"PyMuPDF extraction successful on page {page_num + 1}")
                    return text.strip()
                    
            except ImportError:
                logger.info("PyMuPDF not available, skipping this method")
            except Exception as e:
                logger.warning(f"PyMuPDF extraction failed on page {page_num + 1}: {str(e)}")
            
            logger.warning(f"All OCR strategies failed on page {page_num + 1}")
            
        except Exception as e:
            logger.warning(f"OCR processing failed on page {page_num + 1}: {str(e)}")
        
        return ""
    
    def _extract_text_from_dataframe(self, df: pd.DataFrame) -> List[str]:
        """Extract all text content from a DataFrame"""
        text_content = []
        
        # Extract from all columns and rows
        for col in df.columns:
            for value in df[col].dropna():
                if pd.notna(value) and str(value).strip():
                    text_content.append(str(value).strip())
        
        return text_content
    
    def read_multiple_documents(self, file_paths: List[str]) -> Tuple[List[pd.DataFrame], List[str]]:
        """
        Read multiple documents and combine results
        
        Args:
            file_paths (List[str]): List of file paths
            
        Returns:
            Tuple[List[pd.DataFrame], List[str]]: Combined DataFrames and text
        """
        all_dataframes = []
        all_text_content = []
        
        for file_path in file_paths:
            dataframes, text_content = self.read_document(file_path)
            all_dataframes.extend(dataframes)
            all_text_content.extend(text_content)
        
        logger.info(f"Read {len(file_paths)} documents: {len(all_dataframes)} DataFrames, {len(all_text_content)} text sections")
        return all_dataframes, all_text_content
    
    def _parse_text_lines(self, text: str) -> str:
        """
        Parse text line-by-line to identify and structure key-value pairs
        Also handle table-like structures for aged receivables
        
        Args:
            text (str): Raw text content
            
        Returns:
            str: Structured text with enhanced formatting
        """
        if not text or not text.strip():
            return ""
        
        lines = text.split('\n')
        structured_lines = []
        
        # Check if this looks like an aged receivables report
        is_aged_receivables = any(keyword in text.lower() for keyword in ['aged receivables', 'ageing', 'receivable detail', 'alpha pro'])
        
        if is_aged_receivables:
            # For aged receivables, return raw text to allow proper row extraction in main pipeline
            logger.info("Aged receivables detected - returning raw text for row extraction")
            return text
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for key-value patterns
            if ':' in line or '-' in line:
                # Enhanced formatting for key-value pairs
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip()
                        # Capitalize key for better recognition
                        formatted_key = key.title()
                        structured_lines.append(f"{formatted_key}: {value}")
                        continue
                elif '-' in line and len(line.split('-')) == 2:
                    parts = line.split('-', 1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip()
                        formatted_key = key.title()
                        structured_lines.append(f"{formatted_key}: {value}")
                        continue
            
            # Look for common field indicators
            field_indicators = [
                'invoice', 'account', 'customer', 'client', 'contract', 'number', 'no', 'id',
                'date', 'due', 'amount', 'balance', 'total', 'payment', 'terms', 'name',
                'address', 'phone', 'mobile', 'email', 'contact'
            ]
            
            line_lower = line.lower()
            for indicator in field_indicators:
                if indicator in line_lower:
                    # This might be a field line, format it better
                    if ':' not in line and '-' not in line:
                        # Try to add separators where missing
                        if any(char.isdigit() for char in line):
                            # Likely contains a number, try to separate
                            words = line.split()
                            for i, word in enumerate(words):
                                if word.replace('.', '').replace('-', '').isdigit() or \
                                   ('$' in word) or \
                                   (word.replace('.', '').replace('-', '').replace(',', '').isdigit()):
                                    if i > 0:
                                        key_part = ' '.join(words[:i])
                                        value_part = ' '.join(words[i:])
                                        formatted_key = key_part.title()
                                        structured_lines.append(f"{formatted_key}: {value_part}")
                                        break
                            else:
                                structured_lines.append(line)
                        else:
                            structured_lines.append(line)
                        break
            else:
                # Regular text line
                structured_lines.append(line)
        
        # Join with proper spacing
        structured_text = '\n'.join(structured_lines)
        
        # Log the structured text for debugging
        logger.debug(f"Structured text preview: {structured_text[:300]}...")
        
        return structured_text
    
    def _parse_aged_receivables_text(self, text: str) -> List[Dict[str, str]]:
        """
        Parse aged receivables text specifically for table-like structures
        Returns multiple invoice rows instead of single structured text
        
        Args:
            text (str): Raw text content from aged receivables PDF
            
        Returns:
            List[Dict[str, str]]: List of invoice row data
        """
        lines = text.split('\n')
        invoice_rows = []
        header_data = {}
        
        # Extract header information first
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract company name (usually at top)
            if 'alpha pro' in line.lower() or 'consulting' in line.lower():
                header_data['company name'] = line
            
            # Extract customer name
            elif 'ward' in line.lower() and 'decoration' in line.lower():
                header_data['customer name'] = line
            
            # Extract report date
            elif 'as of' in line.lower() and any(char.isdigit() for char in line):
                header_data['report date'] = line
        
        # Parse table rows
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this is an invoice row
            if self._is_invoice_row(line):
                invoice_data = self._parse_invoice_row(line)
                if invoice_data:
                    # Add header data to each invoice row
                    invoice_data.update(header_data)
                    invoice_rows.append(invoice_data)
        
        logger.info(f"Parsed aged receivables: {len(invoice_rows)} invoice rows found")
        return invoice_rows
    
    def _is_invoice_row(self, line: str) -> bool:
        """
        Check if a line represents an invoice row in aged receivables
        
        Args:
            line (str): Text line to check
            
        Returns:
            bool: True if this looks like an invoice row
        """
        # Invoice rows typically have:
        # - Date pattern (e.g., "1 Sep 2025")
        # - Another date (due date)
        # - Invoice number (e.g., "INV-8554")
        # - Description
        # - Amount (e.g., "2,100.00")
        
        date_pattern = r'\d{1,2}\s+[A-Za-z]{3}\s+\d{4}'
        invoice_pattern = r'INV[-\s]?[0-9]+'
        amount_pattern = r'\d{1,3}(,\d{3})*\.\d{2}'
        
        has_date = bool(re.search(date_pattern, line))
        has_invoice = bool(re.search(invoice_pattern, line))
        has_amount = bool(re.search(amount_pattern, line))
        
        # Must have at least 2 of these patterns
        return sum([has_date, has_invoice, has_amount]) >= 2
    
    def _parse_invoice_row(self, line: str) -> Dict[str, str]:
        """
        Parse a single invoice row into structured data
        
        Args:
            line (str): Invoice row text
            
        Returns:
            Dict[str, str]: Parsed invoice data
        """
        invoice_data = {}
        
        # Extract dates
        date_pattern = r'(\d{1,2}\s+[A-Za-z]{3}\s+\d{4})'
        dates = re.findall(date_pattern, line)
        if len(dates) >= 1:
            invoice_data['Invoice Date'] = dates[0]
        if len(dates) >= 2:
            invoice_data['Due Date'] = dates[1]
        
        # Extract invoice number
        invoice_pattern = r'(INV[-\s]?[0-9]+)'
        invoice_match = re.search(invoice_pattern, line)
        if invoice_match:
            invoice_data['Invoice No'] = invoice_match.group(1)
        
        # Extract amount (look for the last amount in the line)
        amount_pattern = r'(\d{1,3}(,\d{3})*\.\d{2})'
        amounts = re.findall(amount_pattern, line)
        if amounts:
            # Use the last amount as the invoice amount
            invoice_data['Invoice Amount'] = amounts[-1]
        
        # Extract description (text between invoice number and amount)
        if invoice_match:
            desc_start = invoice_match.end()
            # Find where the amount starts
            amount_match = re.search(amount_pattern, line[desc_start:])
            if amount_match:
                desc_end = desc_start + amount_match.start()
                description = line[desc_start:desc_end].strip()
                if description:
                    invoice_data['Description'] = description
        
        return invoice_data


if __name__ == "__main__":
    # Example usage
    reader = DocumentReader()
    
    # Test with a sample file
    test_file = "sample.pdf"
    if Path(test_file).exists():
        dataframes, text_content = reader.read_document(test_file)
        print(f"Extracted {len(dataframes)} DataFrames and {len(text_content)} text sections")
        for i, text in enumerate(text_content[:3]):
            print(f"Text {i+1}: {text[:100]}...")
    else:
        print(f"Test file not found: {test_file}")
