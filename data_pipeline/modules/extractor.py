"""
Enhanced Data Extractor Module
Extracts data from various file formats using multiple extraction strategies
Supports tables, text, and OCR for scanned documents
"""

import pandas as pd
import pdfplumber
import docx
import logging
import re
import io
from pathlib import Path
from typing import List, Dict, Any, Optional
import pytesseract
from pdf2image import convert_from_path
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataExtractor:
    """Enhanced data extractor with multiple extraction strategies"""
    
    def __init__(self):
        """Initialize the Enhanced DataExtractor"""
        self.extracted_data = []
        
    def extract_from_csv(self, file_path: str) -> List[pd.DataFrame]:
        """
        Extract data from CSV file with multiple encoding attempts
        
        Args:
            file_path (str): Path to CSV file
            
        Returns:
            List[pd.DataFrame]: List containing extracted DataFrame
        """
        dataframes = []
        
        try:
            logger.info(f"Extracting data from CSV: {Path(file_path).name}")
            
            # Try different encodings
            encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    if not df.empty:
                        dataframes.append(df)
                        logger.info(f"Successfully extracted {len(df)} rows from CSV using {encoding} encoding")
                        return dataframes
                except UnicodeDecodeError:
                    continue
                except Exception as e:
                    logger.warning(f"Error reading CSV with {encoding}: {str(e)}")
                    continue
            
            # If all encodings fail, try with error handling
            df = pd.read_csv(file_path, encoding='utf-8', errors='ignore')
            if not df.empty:
                dataframes.append(df)
                logger.info(f"Extracted {len(df)} rows from CSV with error handling")
            
        except Exception as e:
            logger.error(f"Failed to extract data from CSV {file_path}: {str(e)}")
            
        return dataframes
    
    def extract_from_excel(self, file_path: str) -> List[pd.DataFrame]:
        """
        Extract data from Excel file (all sheets)
        
        Args:
            file_path (str): Path to Excel file
            
        Returns:
            List[pd.DataFrame]: List of DataFrames, one for each sheet
        """
        dataframes = []
        
        try:
            logger.info(f"Extracting data from Excel: {Path(file_path).name}")
            
            # Get all sheet names
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            
            for sheet_name in sheet_names:
                try:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    if not df.empty:
                        dataframes.append(df)
                        logger.info(f"Extracted {len(df)} rows from sheet '{sheet_name}'")
                    else:
                        logger.warning(f"Sheet '{sheet_name}' is empty, skipping")
                except Exception as e:
                    logger.warning(f"Error reading sheet '{sheet_name}': {str(e)}")
                    continue
            
            logger.info(f"Successfully extracted {len(dataframes)} sheets from Excel file")
            
        except Exception as e:
            logger.error(f"Failed to extract data from Excel {file_path}: {str(e)}")
            
        return dataframes
    
    def extract_from_docx(self, file_path: str) -> List[pd.DataFrame]:
        """
        Extract data from DOCX file using multiple strategies
        
        Args:
            file_path (str): Path to DOCX file
            
        Returns:
            List[pd.DataFrame]: List of DataFrames extracted from DOCX
        """
        dataframes = []
        
        try:
            logger.info(f"Extracting data from DOCX: {Path(file_path).name}")
            
            doc = docx.Document(file_path)
            
            # Strategy 1: Extract tables
            logger.info("Trying table extraction from DOCX")
            table_count = 0
            for table_num, table in enumerate(doc.tables):
                try:
                    # Extract table data
                    table_data = []
                    for row in table.rows:
                        row_data = [cell.text.strip() for cell in row.cells]
                        table_data.append(row_data)
                    
                    if len(table_data) > 1:  # Ensure table has header and data
                        df = pd.DataFrame(table_data[1:], columns=table_data[0])
                        if not df.empty:
                            dataframes.append(df)
                            table_count += 1
                            logger.info(f"Extracted table {table_num+1} with {len(df)} rows")
                    
                except Exception as e:
                    logger.warning(f"Error extracting table {table_num+1}: {str(e)}")
                    continue
            
            if table_count > 0:
                logger.info(f"Successfully extracted {table_count} tables from DOCX")
                return dataframes
            
            # Strategy 2: Extract paragraphs if no tables found
            logger.info("No tables found in DOCX, trying paragraph extraction")
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text.strip())
            
            if paragraphs:
                # Try to structure paragraphs into a DataFrame
                df = self._structure_text_to_dataframe(paragraphs)
                if not df.empty:
                    dataframes.append(df)
                    logger.info(f"Extracted {len(paragraphs)} paragraphs into DataFrame with {len(df)} rows")
                else:
                    logger.warning("Could not structure paragraphs into tabular format")
            else:
                logger.warning("No content found in DOCX file")
            
        except Exception as e:
            logger.error(f"Failed to extract data from DOCX {file_path}: {str(e)}")
            
        return dataframes
    
    def extract_from_pdf(self, file_path: str) -> List[pd.DataFrame]:
        """
        Extract data from PDF using multiple strategies: tables, text, OCR
        
        Args:
            file_path (str): Path to PDF file
            
        Returns:
            List[pd.DataFrame]: List of DataFrames extracted from PDF
        """
        dataframes = []
        
        try:
            logger.info(f"Extracting data from PDF: {Path(file_path).name}")
            
            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)
                logger.info(f"Processing {total_pages} pages")
                
                for page_num, page in enumerate(pdf.pages):
                    logger.info(f"Processing page {page_num + 1}/{total_pages}")
                    
                    # Strategy 1: Table extraction
                    page_dataframes = self._extract_pdf_tables(page, page_num + 1)
                    dataframes.extend(page_dataframes)
                    
                    if page_dataframes:
                        logger.info(f"Found tables on page {page_num + 1}")
                        continue
                    
                    # Strategy 2: Text extraction
                    logger.info(f"No tables found on page {page_num + 1}, trying text extraction")
                    text_dataframes = self._extract_pdf_text(page, page_num + 1)
                    dataframes.extend(text_dataframes)
                    
                    if text_dataframes:
                        logger.info(f"Extracted text from page {page_num + 1}")
                        continue
                    
                    # Strategy 3: OCR fallback
                    logger.info(f"No text layer found on page {page_num + 1}, running OCR")
                    ocr_dataframes = self._extract_pdf_ocr(file_path, page_num)
                    dataframes.extend(ocr_dataframes)
                    
                    if ocr_dataframes:
                        logger.info(f"OCR extraction completed for page {page_num + 1}")
                    else:
                        logger.warning(f"No data extracted from page {page_num + 1}")
            
            logger.info(f"Successfully extracted {len(dataframes)} DataFrames from PDF")
            
        except Exception as e:
            logger.error(f"Failed to extract data from PDF {file_path}: {str(e)}")
            
        return dataframes
    
    def _extract_pdf_tables(self, page, page_num: int) -> List[pd.DataFrame]:
        """
        Extract tables from a PDF page
        
        Args:
            page: pdfplumber page object
            page_num (int): Page number for logging
            
        Returns:
            List[pd.DataFrame]: List of DataFrames from tables
        """
        dataframes = []
        
        try:
            tables = page.extract_tables()
            
            if tables:
                for table_num, table in enumerate(tables):
                    if table and len(table) > 1:  # Ensure table has header and data
                        df = pd.DataFrame(table[1:], columns=table[0])
                        if not df.empty:
                            dataframes.append(df)
                            logger.info(f"Extracted table {table_num+1} from page {page_num} with {len(df)} rows")
                            
        except Exception as e:
            logger.warning(f"Error extracting tables from page {page_num}: {str(e)}")
            
        return dataframes
    
    def _extract_pdf_text(self, page, page_num: int) -> List[pd.DataFrame]:
        """
        Extract text from a PDF page and structure it
        
        Args:
            page: pdfplumber page object
            page_num (int): Page number for logging
            
        Returns:
            List[pd.DataFrame]: List of DataFrames from text
        """
        dataframes = []
        
        try:
            text = page.extract_text()
            
            if text and text.strip():
                # Split text into lines
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                
                if lines:
                    # Try to structure text into a DataFrame
                    df = self._structure_text_to_dataframe(lines)
                    if not df.empty:
                        dataframes.append(df)
                        logger.info(f"Structured {len(lines)} text lines from page {page_num} into DataFrame")
                    else:
                        # Create a simple DataFrame with text as one column
                        df = pd.DataFrame({'TEXT': lines})
                        dataframes.append(df)
                        logger.info(f"Created simple DataFrame with {len(lines)} text lines from page {page_num}")
                        
        except Exception as e:
            logger.warning(f"Error extracting text from page {page_num}: {str(e)}")
            
        return dataframes
    
    def _extract_pdf_ocr(self, file_path: str, page_num: int) -> List[pd.DataFrame]:
        """
        Extract text from PDF page using OCR
        
        Args:
            file_path (str): Path to PDF file
            page_num (int): Page number (0-indexed)
            
        Returns:
            List[pd.DataFrame]: List of DataFrames from OCR
        """
        dataframes = []
        
        try:
            # Convert specific page to image
            images = convert_from_path(file_path, first_page=page_num + 1, last_page=page_num + 1)
            
            if images:
                image = images[0]
                
                # Perform OCR
                text = pytesseract.image_to_string(image)
                
                if text and text.strip():
                    # Split text into lines
                    lines = [line.strip() for line in text.split('\n') if line.strip()]
                    
                    if lines:
                        # Try to structure text into a DataFrame
                        df = self._structure_text_to_dataframe(lines)
                        if not df.empty:
                            dataframes.append(df)
                            logger.info(f"OCR structured {len(lines)} lines from page {page_num + 1}")
                        else:
                            # Create a simple DataFrame with OCR text as one column
                            df = pd.DataFrame({'OCR_TEXT': lines})
                            dataframes.append(df)
                            logger.info(f"OCR created simple DataFrame with {len(lines)} lines from page {page_num + 1}")
                else:
                    logger.warning(f"OCR found no text on page {page_num + 1}")
                    
        except Exception as e:
            logger.error(f"Error during OCR on page {page_num + 1}: {str(e)}")
            
        return dataframes
    
    def _structure_text_to_dataframe(self, text_lines: List[str]) -> pd.DataFrame:
        """
        Attempt to structure text lines into a tabular DataFrame
        
        Args:
            text_lines (List[str]): List of text lines
            
        Returns:
            pd.DataFrame: Structured DataFrame or empty DataFrame if structuring fails
        """
        try:
            # Strategy 1: Look for tab-separated or comma-separated values
            for delimiter in ['\t', ',', ';', '|']:
                if any(delimiter in line for line in text_lines):
                    # Try to parse as delimited data
                    rows = []
                    for line in text_lines:
                        if delimiter in line:
                            rows.append([cell.strip() for cell in line.split(delimiter)])
                    
                    if len(rows) > 1:  # Need at least header and one data row
                        # Use first row as header
                        df = pd.DataFrame(rows[1:], columns=rows[0])
                        if not df.empty:
                            return df
            
            # Strategy 2: Look for patterns that suggest structured data
            # Check if lines have consistent field patterns (like "Name: John")
            pattern_data = []
            for line in text_lines:
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        pattern_data.append([parts[0].strip(), parts[1].strip()])
            
            if pattern_data:
                df = pd.DataFrame(pattern_data, columns=['FIELD', 'VALUE'])
                if not df.empty:
                    return df
            
            # Strategy 3: Create a single-column DataFrame
            df = pd.DataFrame({'CONTENT': text_lines})
            return df
            
        except Exception as e:
            logger.debug(f"Error structuring text to DataFrame: {str(e)}")
            return pd.DataFrame()
    
    def extract_all_files(self, categorized_files: Dict[str, List[str]]) -> List[pd.DataFrame]:
        """
        Extract data from all files in the categorized dictionary
        Universal extraction without template filtering
        
        Args:
            categorized_files (Dict[str, List[str]]): Dictionary with file types and paths
            
        Returns:
            List[pd.DataFrame]: List of all extracted DataFrames
        """
        all_dataframes = []
        
        for file_type, file_paths in categorized_files.items():
            if not file_paths:
                continue
                
            logger.info(f"Processing {len(file_paths)} {file_type} files")
            
            for file_path in file_paths:
                try:
                    if file_type == 'csv':
                        dfs = self.extract_from_csv(file_path)
                        all_dataframes.extend(dfs)
                        
                    elif file_type == 'excel':
                        dfs = self.extract_from_excel(file_path)
                        all_dataframes.extend(dfs)
                        
                    elif file_type == 'pdf':
                        dfs = self.extract_from_pdf(file_path)
                        all_dataframes.extend(dfs)
                        
                    elif file_type == 'docx':
                        dfs = self.extract_from_docx(file_path)
                        all_dataframes.extend(dfs)
                        
                except Exception as e:
                    logger.error(f"Error processing file {file_path}: {str(e)}")
                    continue
        
        logger.info(f"Total DataFrames extracted: {len(all_dataframes)}")
        return all_dataframes


if __name__ == "__main__":
    # Example usage
    extractor = DataExtractor()
    
    # Test with a sample file
    test_files = {
        'csv': ['test.csv'],
        'excel': ['test.xlsx'],
        'pdf': ['test.pdf'],
        'docx': ['test.docx']
    }
    
    dataframes = extractor.extract_all_files(test_files)
    print(f"Extracted {len(dataframes)} DataFrames")
