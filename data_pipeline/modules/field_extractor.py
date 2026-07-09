"""
Field Extractor Module
Extract structured fields using regex patterns and NLP entity recognition
"""

import re
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FieldExtractor:
    """Extract structured fields from document content"""
    
    def __init__(self):
        """Initialize the Field Extractor with regex patterns"""
        self.patterns = {
            # Account/Invoice patterns
            'account_number': [
                r'account\s*#?:?\s*([A-Z0-9-]+)',
                r'account\s*number:?\s*([A-Z0-9-]+)',
                r'ac\s*#?:?\s*([A-Z0-9-]+)',
                r'([A-Z]{2,4}\d{6,8})',
            ],
            'invoice_number': [
                r'invoice\s*#?:?\s*([A-Z0-9-]+)',
                r'invoice\s*no:?\s*([A-Z0-9-]+)',
                r'inv\s*#?:?\s*([A-Z0-9-]+)',
                r'bill\s*#?:?\s*([A-Z0-9-]+)',
                r'receipt\s*#?:?\s*([A-Z0-9-]+)',
            ],
            'contract_number': [
                r'contract\s*#?:?\s*([A-Z0-9-]+)',
                r'contract\s*no:?\s*([A-Z0-9-]+)',
                r'agreement\s*#?:?\s*([A-Z0-9-]+)',
                r'ctr\s*#?:?\s*([A-Z0-9-]+)',
            ],
            
            # Personal information patterns
            'customer_name': [
                r'customer:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)',
                r'client:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)',
                r'name:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)',
                r'([A-Z][a-z]+\s+[A-Z][a-z]+)(?=\s+(?:account|invoice|contract|email|phone))',
            ],
            'first_name': [
                r'first\s*name:?\s*([A-Z][a-z]+)',
                r'given\s*name:?\s*([A-Z][a-z]+)',
            ],
            'last_name': [
                r'last\s*name:?\s*([A-Z][a-z]+)',
                r'surname:?\s*([A-Z][a-z]+)',
                r'family\s*name:?\s*([A-Z][a-z]+)',
            ],
            
            # Contact information patterns
            'email': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
                r'email:?\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
            ],
            'phone': [
                r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
                r'\b\+?\d{1,3}[-.]?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
                r'phone:?\s*([+]?[\d\s\-\(\)]{10,})',
                r'tel:?\s*([+]?[\d\s\-\(\)]{10,})',
                r'mobile:?\s*([+]?[\d\s\-\(\)]{10,})',
            ],
            
            # Date patterns
            'invoice_date': [
                r'invoice\s*date:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'date:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})(?=\s+(?:invoice|bill|receipt))',
            ],
            'due_date': [
                r'due\s*date:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'payment\s*due:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})(?=\s+(?:due|payment))',
            ],
            'date': [
                r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
                r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b',
                r'\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}\b',
                r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{2,4}\b',
            ],
            
            # Currency patterns
            'total_amount': [
                r'total:?\s*\$?\s*([\d,]+\.?\d{0,2})',
                r'amount:?\s*\$?\s*([\d,]+\.?\d{0,2})',
                r'subtotal:?\s*\$?\s*([\d,]+\.?\d{0,2})',
                r'\$([\d,]+\.?\d{0,2})(?=\s+(?:total|amount))',
            ],
            'outstanding_balance': [
                r'balance:?\s*\$?\s*([\d,]+\.?\d{0,2})',
                r'outstanding:?\s*\$?\s*([\d,]+\.?\d{0,2})',
                r'due:?\s*\$?\s*([\d,]+\.?\d{0,2})',
                r'\$([\d,]+\.?\d{0,2})(?=\s+(?:balance|outstanding|due))',
            ],
            'currency': [
                r'\$\s*([\d,]+\.?\d{0,2})',
                r'([\d,]+\.?\d{0,2})\s*(?:USD|CAD|EUR|GBP|AUD)',
                r'(?:USD|CAD|EUR|GBP|AUD)\s*([\d,]+\.?\d{0,2})',
            ],
            
            # Business information patterns
            'company_name': [
                r'company:?\s*([A-Z][A-Za-z\s&]+)',
                r'organization:?\s*([A-Z][A-Za-z\s&]+)',
                r'business:?\s*([A-Z][A-Za-z\s&]+)',
                r'([A-Z][A-Za-z\s&]+)(?=\s+(?:Inc|Ltd|LLC|Corp))',
            ],
            'address': [
                r'\d+\s+([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'address:?\s*(\d+\s+[A-Z][a-z\s]+)',
            ],
            'city': [
                r'city:?\s*([A-Z][a-z]+)',
                r'([A-Z][a-z]+)(?=\s*,\s*[A-Z]{2})',
            ],
            'country': [
                r'country:?\s*([A-Z][a-z]+)',
                r'(?:USA|Canada|UK|United\s+States|United\s+Kingdom|Australia|Germany|France|Italy|Spain|Japan|China|India)',
            ],
            
            # Payment patterns
            'payment_term': [
                r'payment\s*term:?\s*([A-Za-z0-9\s]+)',
                r'term:?\s*([A-Za-z0-9\s]+)',
                r'due\s*in\s+(\d+\s+(?:days|weeks|months))',
                r'(?:net\s*\d+|immediate|upon\s+receipt)',
            ],
            'payment_mode': [
                r'payment\s*mode:?\s*([A-Za-z\s]+)',
                r'payment\s*method:?\s*([A-Za-z\s]+)',
                r'(?:cash|check|bank\s+transfer|credit\s+card|paypal|wire)',
            ],
        }
    
    def extract_fields(self, text_content: List[str]) -> Dict[str, Any]:
        """
        Extract structured fields from text content
        
        Args:
            text_content (List[str]): List of text sections
            
        Returns:
            Dict[str, Any]: Extracted fields
        """
        extracted_fields = {}
        
        # Combine all text for analysis
        combined_text = ' '.join(text_content)
        
        for field_name, pattern_list in self.patterns.items():
            for pattern in pattern_list:
                try:
                    matches = re.findall(pattern, combined_text, re.IGNORECASE)
                    if matches:
                        # Take the first match for most fields
                        if field_name not in extracted_fields:
                            extracted_fields[field_name] = matches[0] if len(matches) == 1 else matches
                        break  # Stop after first successful pattern match
                except Exception as e:
                    logger.debug(f"Pattern matching error for {field_name}: {str(e)}")
                    continue
        
        # Post-process extracted fields
        extracted_fields = self._post_process_fields(extracted_fields)
        
        logger.info(f"Extracted {len(extracted_fields)} fields")
        return extracted_fields
    
    def _post_process_fields(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        """
        Post-process extracted fields to clean and normalize data
        
        Args:
            fields (Dict[str, Any]): Raw extracted fields
            
        Returns:
            Dict[str, Any]: Processed fields
        """
        processed_fields = {}
        
        for field_name, value in fields.items():
            if isinstance(value, list):
                processed_fields[field_name] = value[0] if value else ""
            else:
                processed_fields[field_name] = str(value) if value else ""
            
            # Clean up common field types
            if field_name in ['invoice_date', 'due_date', 'date']:
                processed_fields[field_name] = self._normalize_date(processed_fields[field_name])
            elif field_name in ['total_amount', 'outstanding_balance', 'currency']:
                processed_fields[field_name] = self._normalize_currency(processed_fields[field_name])
            elif field_name in ['phone']:
                processed_fields[field_name] = self._normalize_phone(processed_fields[field_name])
            elif field_name in ['email']:
                processed_fields[field_name] = self._normalize_email(processed_fields[field_name])
        
        return processed_fields
    
    def _normalize_date(self, date_str: str) -> str:
        """Normalize date format"""
        if not date_str:
            return ""
        
        try:
            # Try to parse and reformat date
            date_formats = [
                '%m/%d/%Y', '%m-%d-%Y', '%d/%m/%Y', '%d-%m-%Y',
                '%Y/%m/%d', '%Y-%m-%d', '%m/%d/%y', '%m-%d-%y'
            ]
            
            for fmt in date_formats:
                try:
                    parsed_date = datetime.strptime(date_str, fmt)
                    return parsed_date.strftime('%Y-%m-%d')
                except ValueError:
                    continue
        except Exception:
            pass
        
        return date_str
    
    def _normalize_currency(self, amount_str: str) -> str:
        """Normalize currency format"""
        if not amount_str:
            return ""
        
        try:
            # Remove currency symbols and commas
            clean_amount = re.sub(r'[^\d.]', '', amount_str)
            if clean_amount:
                return str(float(clean_amount))
        except Exception:
            pass
        
        return amount_str
    
    def _normalize_phone(self, phone_str: str) -> str:
        """Normalize phone number format"""
        if not phone_str:
            return ""
        
        # Remove all non-digit characters except +
        clean_phone = re.sub(r'[^\d+]', '', phone_str)
        return clean_phone
    
    def _normalize_email(self, email_str: str) -> str:
        """Normalize email format"""
        if not email_str:
            return ""
        
        # Convert to lowercase and strip
        return email_str.lower().strip()
    
    def extract_fields_from_multiple_documents(self, documents_text: List[List[str]]) -> List[Dict[str, Any]]:
        """
        Extract fields from multiple documents
        
        Args:
            documents_text (List[List[str]]): List of text content for each document
            
        Returns:
            List[Dict[str, Any]]: Extracted fields for each document
        """
        results = []
        
        for i, text_content in enumerate(documents_text):
            fields = self.extract_fields(text_content)
            fields['document_index'] = i
            results.append(fields)
        
        return results
    
    def add_custom_pattern(self, field_name: str, patterns: List[str]):
        """
        Add custom extraction patterns for a field
        
        Args:
            field_name (str): Name of the field
            patterns (List[str]): List of regex patterns
        """
        if field_name not in self.patterns:
            self.patterns[field_name] = []
        
        self.patterns[field_name].extend(patterns)
        logger.info(f"Added {len(patterns)} custom patterns for {field_name}")
    
    def get_extraction_summary(self, extracted_fields_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of field extraction results
        
        Args:
            extracted_fields_list (List[Dict[str, Any]]): List of extracted fields
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        if not extracted_fields_list:
            return {'total_documents': 0, 'field_coverage': {}, 'total_fields_extracted': 0}
        
        # Calculate field coverage
        field_counts = {}
        total_fields = 0
        
        for fields in extracted_fields_list:
            for field_name, value in fields.items():
                if field_name != 'document_index' and value and str(value).strip():
                    field_counts[field_name] = field_counts.get(field_name, 0) + 1
                    total_fields += 1
        
        # Calculate coverage percentages
        field_coverage = {}
        total_docs = len(extracted_fields_list)
        
        for field_name, count in field_counts.items():
            field_coverage[field_name] = {
                'count': count,
                'coverage': (count / total_docs) * 100
            }
        
        return {
            'total_documents': total_docs,
            'field_coverage': field_coverage,
            'total_fields_extracted': total_fields,
            'unique_fields_found': len(field_counts)
        }


if __name__ == "__main__":
    # Example usage
    extractor = FieldExtractor()
    
    # Test with sample text
    sample_text = [
        "Invoice #INV-2024-001",
        "Account Number: ACC123456",
        "Customer: John Smith",
        "Email: john.smith@example.com",
        "Phone: (555) 123-4567",
        "Invoice Date: 03/15/2024",
        "Due Date: 04/15/2024",
        "Total: $1,234.56",
        "Payment Term: Net 30"
    ]
    
    extracted = extractor.extract_fields(sample_text)
    print("Extracted fields:")
    for field, value in extracted.items():
        print(f"  {field}: {value}")
