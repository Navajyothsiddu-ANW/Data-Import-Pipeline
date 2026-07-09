"""
Field Detector Module
Detect useful structured information from documents
"""

import re
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FieldDetector:
    """Detect useful structured information from documents"""
    
    def __init__(self):
        """Initialize Field Detector with comprehensive patterns"""
        self.field_patterns = {
            # Account and identifiers
            'account number': [
                r'account\s*#?:?\s*([A-Z0-9-]+)',
                r'account\s*number:?\s*([A-Z0-9-]+)',
                r'ac\s*#?:?\s*([A-Z0-9-]+)',
                r'customer\s*account:?\s*([A-Z0-9-]+)',
                r'client\s*account:?\s*([A-Z0-9-]+)',
                r'account\s*no:?\s*([A-Z0-9-]+)',
                r'acct\s*#?:?\s*([A-Z0-9-]+)'
            ],
            'customer id': [
                r'customer\s*id:?\s*([A-Z0-9-]+)',
                r'client\s*id:?\s*([A-Z0-9-]+)',
                r'customer\s*#?:?\s*([A-Z0-9-]+)',
                r'customer\s*code:?\s*([A-Z0-9-]+)',
                r'cust\s*id:?\s*([A-Z0-9-]+)',
                r'client\s*code:?\s*([A-Z0-9-]+)'
            ],
            'contract number': [
                r'contract\s*#?:?\s*([A-Z0-9-]+)',
                r'contract\s*no:?\s*([A-Z0-9-]+)',
                r'agreement\s*#?:?\s*([A-Z0-9-]+)',
                r'contract\s*id:?\s*([A-Z0-9-]+)',
                r'contract\s*number:?\s*([A-Z0-9-]+)',
                r'agreement\s*no:?\s*([A-Z0-9-]+)'
            ],
            'invoice number': [
                r'(?:invoice\s*(?:no|number|num))?[:-]?\s*([A-Z0-9-]{3,20})',
                r'inv\s*#?:?\s*([A-Z0-9-]{3,20})',
                r'bill\s*#?:?\s*([A-Z0-9-]{3,20})',
                r'receipt\s*#?:?\s*([A-Z0-9-]{3,20})',
                r'invoice\s*id:?\s*([A-Z0-9-]{3,20})',
                r'invoice\s*ref:?\s*([A-Z0-9-]{3,20})',
                r'inv\s*no:?\s*([A-Z0-9-]{3,20})',
                r'bill\s*no:?\s*([A-Z0-9-]{3,20})',
                r'invoice\s*#?\s*([A-Z0-9-]{3,20})',
                r'INV[-\s#]?([0-9]{3,15})',
                r'Bill[-\s#]?([0-9]{3,15})'
            ],
            
            # Financial information
            'total amount': [
                r'(?:total\s*amount|amount|subtotal|grand\s*total|invoice\s*amount)[:\s]*\$?([\d,]+\.\d{2})',
                r'(?:total|amount)[:\s]*\$?([\d,]+\.\d{2})',
                r'\$?([\d,]+\.\d{2})\s*(?:total|amount)',
                r'(?:balance\s*due|balance)[:\s]*\$?([\d,]+\.\d{2})',
                r'([A-Z]{0,3}\s?\d{1,3}(,\d{3})*\.\d{2})\s*(?:USD|EUR|GBP|AED)?'
            ],
            'outstanding balance': [
                r'(?:outstanding\s*balance|balance|amount\s*due|current\s*balance)[:\s]*\$?([\d,]+\.\d{2})',
                r'balance[:\s]*\$?([\d,]+\.\d{2})',
                r'outstanding[:\s]*\$?([\d,]+\.\d{2})',
                r'(?:Balance|Outstanding)[:\s]*\$?([\d,]+\.\d{2})'
            ],
            'settlement amount': [
                r'(?:settlement\s*amount|final\s*amount|payment\s*amount|settlement)[:\s]*\$?([\d,]+\.\d{2})',
                r'settlement[:\s]*\$?([\d,]+\.\d{2})',
                r'payment[:\s]*\$?([\d,]+\.\d{2})'
            ],
            
            # Dates
            'invoice date': [
                r'(?:invoice\s*date|bill\s*date|date|invoice\s*dated)[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'(\d{1,2}[\s-][A-Za-z]{3}[\s-]\d{4})',
                r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'([A-Za-z]{3,9}\s+\d{1,2},\s+\d{4})',
                r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})'
            ],
            'due date': [
                r'(?:due\s*date|payment\s*due|maturity\s*date|expiry\s*date)[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'due[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'payment\s*due[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'(\d{1,2}[\s-][A-Za-z]{3}[\s-]\d{4})\s*(?:due|payable)',
                r'([A-Za-z]{3,9}\s+\d{1,2},\s+\d{4})\s*(?:due|payable)'
            ],
            'installment start date': [
                r'installment\s*start\s*date:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'first\s*installment:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'payment\s*start:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
            ],
            
            # Payment terms
            'payment term': [
                r'payment\s*terms?:?\s*([A-Za-z0-9\s]+)',
                r'terms?:?\s*([A-Za-z0-9\s]+)',
                r'due\s*in\s+(\d+\s+(?:days|weeks|months))',
                r'(?:net\s*\d+|immediate|upon\s+receipt)'
            ],
            'payment mode': [
                r'payment\s*mode:?\s*([A-Za-z\s]+)',
                r'payment\s*method:?\s*([A-Za-z\s]+)',
                r'(?:cash|check|bank\s+transfer|credit\s+card|paypal|wire)'
            ],
            'installment frequency': [
                r'installment\s*frequency:?\s*([A-Za-z]+)',
                r'payment\s*frequency:?\s*([A-Za-z]+)',
                r'(?:monthly|weekly|bi-weekly|quarterly|annually|daily)'
            ],
            'number of installments': [
                r'number\s*of\s*installments?:?\s*(\d+)',
                r'installments?:?\s*(\d+)',
                r'total\s*installments?:?\s*(\d+)'
            ],
            
            # Personal information
            'first name': [
                r'first\s*name:?\s*([A-Z][a-z]+)',
                r'given\s*name:?\s*([A-Z][a-z]+)',
                r'forename:?\s*([A-Z][a-z]+)'
            ],
            'last name': [
                r'last\s*name:?\s*([A-Z][a-z]+)',
                r'surname:?\s*([A-Z][a-z]+)',
                r'family\s*name:?\s*([A-Z][a-z]+)'
            ],
            'customer name': [
                r'customer:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
                r'client:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
                r'name:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)'
            ],
            'contact person': [
                r'contact\s*person:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)',
                r'attention:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)',
                r'attn:?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)'
            ],
            
            # Contact information
            'email': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
                r'email:?\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})',
                r'e-mail:?\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})'
            ],
            'phone': [
                r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
                r'\b\+?\d{1,3}[-.]?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
                r'phone:?\s*([+]?[\d\s\-\(\)]{10,})',
                r'tel:?\s*([+]?[\d\s\-\(\)]{10,})',
                r'mobile:?\s*([+]?[\d\s\-\(\)]{10,})'
            ],
            'contact phone number': [
                r'contact\s*phone:?\s*([+]?[\d\s\-\(\)]{10,})',
                r'contact\s*number:?\s*([+]?[\d\s\-\(\)]{10,})'
            ],
            'mobile no': [
                r'mobile:?\s*([+]?[\d\s\-\(\)]{10,})',
                r'mobile\s*no:?\s*([+]?[\d\s\-\(\)]{10,})',
                r'cell:?\s*([+]?[\d\s\-\(\)]{10,})'
            ],
            
            # Business information
            'company name': [
                r'company:?\s*([A-Z][A-Za-z\s&]+)',
                r'organization:?\s*([A-Z][A-Za-z\s&]+)',
                r'business:?\s*([A-Z][A-Za-z\s&]+)',
                r'([A-Z][A-Za-z\s&]+)(?=\s+(?:Inc|Ltd|LLC|Corp|Company|Co))'
            ],
            'address': [
                r'\d+\s+([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'address:?\s*(\d+\s+[A-Z][a-z\s]+)',
                r'street:?\s*(\d+\s+[A-Z][a-z\s]+)'
            ],
            'city': [
                r'city:?\s*([A-Z][a-z]+)',
                r'([A-Z][a-z]+)(?=\s*,\s*[A-Z]{2})'
            ],
            'country': [
            ],
            'nationality': [
                r'nationality:?\s*([A-Z][a-z]+)',
                r'citizenship:?\s*([A-Z][a-z]+)',
            ],
            'trading license': [
                r'trading\s*license:?\s*([A-Z0-9]+)',
                r'license:?\s*([A-Z0-9]+)',
                r'permit:?\s*([A-Z0-9]+)',
            ],
            
            # Payment links
            'invoice payment link': [
                r'payment\s*link:?\s*(https?://[^\s]+)',
                r'pay\s*now:?\s*(https?://[^\s]+)',
                r'invoice\s*link:?\s*(https?://[^\s]+)',
            ],
            
            # Company/Organization names
            'company': [
                r'company\s*name:?\s*([A-Za-z\s&]+)',
                r'organization:?\s*([A-Za-z\s&]+)',
                r'business\s*name:?\s*([A-Za-z\s&]+)',
            ],
        }
    
    def detect_fields(self, text: str) -> Dict[str, Any]:
        """
        Detect all fields in text using pattern matching and key-value extraction
        Also handle aged receivables multiple rows
        
        Args:
            text (str): Input text
            
        Returns:
            Dict[str, Any]: Detected fields with confidence scores
        """
        # Check if this is aged receivables data
        is_aged_receivables = any(keyword in text.lower() for keyword in ['aged receivables', 'ageing', 'receivable detail', 'alpha pro'])
        
        if is_aged_receivables:
            # For aged receivables, return multiple rows
            multiple_rows = self._extract_aged_receivables_rows(text)
            logger.info(f"Extracted {len(multiple_rows)} invoice rows from aged receivables text")
            if multiple_rows:
                logger.info(f"Sample row data: {multiple_rows[0]}")
                # Return the first row for compatibility with existing pipeline
                # But also store all rows in the result for later processing
                first_row = multiple_rows[0] if multiple_rows else {}
                return {
                    'fields': first_row,
                    'confidence_scores': {field: 0.8 for field in first_row.keys()},
                    'total_fields_detected': len(first_row),
                    'method': 'aged_receivables_row_extraction',
                    'all_rows': multiple_rows  # Store all rows for processing
                }
            else:
                logger.info("No aged receivables rows found")
        
        detected_fields = {}
        confidence_scores = {}
        
        # Log text preview for debugging
        logger.info(f"Extracting fields from text (first 200 chars): {text[:200]}...")
        
        # First try key-value pair extraction (higher priority)
        kv_fields = self.extract_key_value_pairs(text)
        detected_fields.update(kv_fields)
        for field in kv_fields:
            confidence_scores[field] = 0.8  # High confidence for KV pairs
        
        # Then try specific patterns with labels
        for field_name, patterns in self.field_patterns.items():
            if field_name not in detected_fields:  # Don't overwrite KV pairs
                field_value = None
                pattern_used = None
                
                for pattern in patterns:
                    try:
                        matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
                        if matches:
                            # Take the first match for most fields
                            if isinstance(matches[0], tuple):
                                field_value = matches[0][0] if matches[0][0] else matches[0][1]
                            else:
                                field_value = matches[0]
                            pattern_used = pattern
                            break
                    except Exception as e:
                        logger.debug(f"Pattern error for {field_name}: {str(e)}")
                        continue
                
                if field_value:
                    detected_fields[field_name] = field_value
                    confidence_scores[field_name] = self._calculate_confidence(field_name, field_value, pattern_used)
        
        # Fallback to general patterns if no specific matches
        if len(detected_fields) < 5:  # If we didn't find enough fields
            general_fields = self._apply_general_patterns(text)
            for field, value in general_fields.items():
                if field not in detected_fields:
                    detected_fields[field] = value
                    confidence_scores[field] = 0.6  # Medium confidence for general patterns
        
        logger.info(f"Detected {len(detected_fields)} fields: {list(detected_fields.keys())}")
        
        return {
            'fields': detected_fields,
            'confidence_scores': confidence_scores,
            'total_fields_detected': len(detected_fields),
            'method': 'enhanced_pattern_matching'
        }
    
    def _apply_general_patterns(self, text: str) -> Dict[str, str]:
        """
        Apply general patterns to extract common fields
        
        Args:
            text (str): Text to analyze
            
        Returns:
            Dict[str, str]: Extracted general fields
        """
        import re
        from datetime import datetime
        
        general_fields = {}
        
        try:
            # Find account number using general patterns
            patterns = [
                r'\b(?:ACC|AC|ACCOUNT)\s*[:#]?\s*([A-Z0-9-]{4,12})\b',
                r'\b([A-Z]{2,4}\d{6,10})\b',
                r'\b\d{8,12}\b',
                r'\bWard\s*(\d{4})\b'
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    general_fields['ACCOUNT NUMBER'] = matches[0]
                    break
            
            # Extract dates
            date_patterns = [
                r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',  # MM/DD/YYYY, MM-DD-YY
                r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b',  # YYYY/MM/DD
                r'\b\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}\b',  # Month DD YYYY
            ]
            
            dates = []
            for pattern in date_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                dates.extend(matches)
            
            if dates:
                general_fields['INVOICE DATE'] = dates[0]
                if len(dates) > 1:
                    general_fields['DUE DATE'] = dates[1]
            
            # Extract amounts
            amount_patterns = [
                r'\$\s*\d{1,3}(?:,\d{3})*(?:\.\d{2})?',  # $1,234.56
                r'\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s*(?:USD|EUR|GBP|AED)?',  # 1,234.56 USD
            ]
            
            amounts = []
            for pattern in amount_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                amounts.extend(matches)
            
            if amounts:
                general_fields['INVOICE AMOUNT'] = amounts[0]
                general_fields['OUTSTANDING AMOUNT'] = amounts[0]
            
            # Extract invoice numbers
            invoice_patterns = [
                r'(?:Invoice|Inv|Bill)\s*(?:No|Number|#)?\s*[:#]?\s*([A-Z0-9-]+)',
                r'\b(?:INV|INVOICE)?\s*#?\s*([A-Z0-9-]{4,})\b',
            ]
            
            for pattern in invoice_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    general_fields['INVOICE NO'] = match.group(1)
                    break
            
            # Extract company names (simple pattern)
            company_patterns = [
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+(?:\s+(?:Ltd|LLC|Inc|Corp|Co|Ltd|DMCC)))',
            ]
            
            for pattern in company_patterns:
                match = re.search(pattern, text)
                if match:
                    general_fields['COMPANY'] = match.group(1)
                    break
            
            logger.info(f"General patterns extracted {len(general_fields)} fields")
            
        except Exception as e:
            logger.error(f"Error applying general patterns: {str(e)}")
        
        return general_fields
    
    def _find_invoice_number_general(self, text: str) -> str:
        """Find invoice number using general patterns"""
        patterns = [
            r'\b(?:INV|INVOICE|BILL)\s*[:#]?\s*([A-Z0-9-]{4,20})\b',
            r'\b([A-Z]{2,4}-\d{4,8})\b',
            r'\bSOA[-\s]?(\d{4})\b'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        return ""
    
    def _find_customer_name_general(self, text: str) -> str:
        """Find customer name using general patterns"""
        patterns = [
            r'\b(?:Dear|To|Customer|Client)[:\s]+([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
            r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\s*(?:<|@)',
            r'\b(?:Mr|Mrs|Ms|Dr)\.?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        return ""
    
    def _find_company_name_general(self, text: str) -> str:
        """Find company name using general patterns"""
        patterns = [
            r'\b([A-Z][A-Za-z\s&]+(?:Ltd|LLC|Inc|Corp|Company|Co|Limited|Consulting|Partners))\b',
            r'\bAlpha\s+Pro\s+Partners\b',
            r'\b([A-Z][A-Za-z\s]{10,50})\s*(?:Team|Department|Division)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        return ""
    
    def _find_amount_general(self, text: str) -> str:
        """Find monetary amounts using general patterns"""
        patterns = [
            r'\$?\s*([\d,]{1,10}\.\d{2})',
            r'\$?\s*([\d,]{1,10})',
            r'(?:USD|EUR|GBP|AED)\s*([\d,]{1,10}\.\d{2})',
            r'([A-Z]{3}\s*[\d,]{1,10}\.\d{2})'
        ]
        
        amounts = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            amounts.extend(matches)
        
        # Return the largest amount found
        if amounts:
            try:
                numeric_amounts = []
                for amount in amounts:
                    clean_amount = amount.replace(',', '')
                    if clean_amount.replace('.', '').isdigit():
                        numeric_amounts.append(float(clean_amount))
                
                if numeric_amounts:
                    return str(max(numeric_amounts))
            except:
                pass
        
        return ""
    
    def _find_date_general(self, text: str) -> str:
        """Find dates using general patterns"""
        patterns = [
            r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',
            r'\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b',
            r'\b([A-Z][a-z]{2,9}\s+\d{1,2},?\s+\d{4})\b',
            r'\b(\d{1,2}\s+[A-Z][a-z]{2,9}\s+\d{4})\b'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        return ""
    
    def _find_email_general(self, text: str) -> str:
        """Find email addresses"""
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(pattern, text)
        if matches:
            return matches[0]  # Return first email found
        return ""
    
    def _find_phone_general(self, text: str) -> str:
        """Find phone numbers"""
        patterns = [
            r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            r'\b\+?\d{1,3}[-.]?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
            r'\b\d{2,4}[-.\s]?\d{2,4}[-.\s]?\d{4,6}\b'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return ""
    
    def detect_fields_from_multiple_texts(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Detect fields from multiple text sections
        
        Args:
            texts (List[str]): List of text sections
            
        Returns:
            List[Dict[str, Any]]: Detected fields for each text
        """
        results = []
        
        for i, text in enumerate(texts):
            if isinstance(text, list):
                text = ' '.join(text)
            
            detection_result = self.detect_fields(text)
            detection_result['text_index'] = i
            results.append(detection_result)
        
        return results
    
    def extract_key_value_pairs(self, text: str) -> Dict[str, str]:
        """
        Extract key-value pairs from text using improved patterns
        Also handle aged receivables invoice rows
        
        Args:
            text (str): Text to extract from
            
        Returns:
            Dict[str, str]: Extracted key-value pairs
        """
        kv_pairs = {}
        
        # Check if this is aged receivables data
        is_aged_receivables = any(keyword in text.lower() for keyword in ['aged receivables', 'ageing', 'receivable detail', 'alpha pro'])
        
        if is_aged_receivables:
            # For aged receivables, don't extract KV pairs - let the row extraction handle it
            logger.info("Aged receivables detected - skipping KV pair extraction, using row extraction")
            return kv_pairs
        
        # Enhanced key-value patterns (only for non-aged receivables)
        kv_patterns = [
            # Standard format: Key: Value
            r'([A-Za-z\s]+(?:Number|No|ID|Code|Date|Amount|Balance|Due|Total|Payment|Terms|Name|Address|Phone|Email|Contact))[:\s-]+([^\n\r]+?)(?=\n|$|[A-Z][a-z]+:)',
            
            # Invoice/Account patterns
            r'(?:Invoice\s*(?:No|Number|Num|ID)|Account\s*(?:No|Number|Num|ID)|Contract\s*(?:No|Number|Num|ID)|Customer\s*(?:ID|Code|No|Number))[:\s-]+([A-Z0-9\-\s]+)',
            
            # Amount patterns
            r'(?:Total\s*Amount|Amount|Balance|Outstanding|Due|Payment|Settlement)[:\s-]+\$?([\d,]+\.\d{2})',
            
            # Date patterns
            r'(?:Invoice\s*Date|Bill\s*Date|Date|Due\s*Date|Payment\s*Date|Maturity\s*Date|Expiry\s*Date|Start\s*Date)[:\s-]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+[A-Za-z]{3}\s+\d{4})',
            
            # Customer/Company patterns
            r'(?:Customer\s*Name|Client\s*Name|Company|Business|Organization|Client|Customer)[:\s-]+([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            
            # Contact patterns
            r'(?:Phone|Mobile|Contact|Tel|Telephone)[:\s-]+(\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})',
            r'(?:Email|E-mail|Mail)[:\s-]+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            
            # Address patterns
            r'(?:Address|Location|Premises)[:\s-]+([^\n\r]+?(?:\n[A-Za-z0-9\s,.-]+){1,3})',
            
            # Payment terms
            r'(?:Payment\s*Terms|Terms|Net|Due|Payable)[:\s-]+([A-Za-z0-9\s]+)',
            
            # Simple key: value (case insensitive)
            r'([A-Za-z\s]{3,20})[:\s-]+([^\n\r]+?)(?=\n|[A-Z][a-z]+:|$)'
        ]
        
        # Apply patterns
        for pattern in kv_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                if len(match) == 2:
                    key, value = match
                    key = key.strip().lower()
                    value = value.strip()
                    
                    # Clean and validate the value
                    if value and len(value) > 0:
                        # Map common keys to standard field names
                        key_mapping = {
                            'invoice no': 'invoice number',
                            'invoice number': 'invoice number',
                            'invoice no.': 'invoice number',
                            'invoice num': 'invoice number',
                            'account no': 'account number',
                            'account number': 'account number',
                            'account no.': 'account number',
                            'customer id': 'customer id',
                            'customer name': 'customer name',
                            'client name': 'customer name',
                            'company': 'company name',
                            'total amount': 'total amount',
                            'amount': 'total amount',
                            'balance': 'outstanding balance',
                            'outstanding balance': 'outstanding balance',
                            'due date': 'due date',
                            'invoice date': 'invoice date',
                            'payment terms': 'payment term',
                            'phone': 'phone number',
                            'mobile': 'phone number',
                            'email': 'email',
                            'address': 'address'
                        }
                        
                        # Map to standard key
                        standard_key = key_mapping.get(key, key)
                        
                        # Only add if not already present or if current value is better
                        if standard_key not in kv_pairs or len(value) > len(kv_pairs[standard_key]):
                            kv_pairs[standard_key] = value
        
        logger.info(f"Extracted {len(kv_pairs)} key-value pairs")
        return kv_pairs
    
    def extract_multiple_rows(self, text: str) -> List[Dict[str, str]]:
        """
        Extract multiple invoice rows from aged receivables text
        
        Args:
            text (str): Text containing aged receivables data
            
        Returns:
            List[Dict[str, str]]: List of extracted invoice rows
        """
        # Use the same keywords as the main pipeline
        is_aged_receivables = any(keyword in text.lower() for keyword in [
            'aged receivables', 'ageing', 'receivable detail', 'alpha pro', 
            'ward', 'decoration', 'consulting', 'invoice', 'inv-', 'accounting'
        ])
        
        if is_aged_receivables:
            logger.info("Aged receivables detected - calling _extract_aged_receivables_rows")
            return self._extract_aged_receivables_rows(text)
        
        logger.info("Not aged receivables - returning empty rows")
        return []
    
    def _extract_aged_receivables_rows(self, text: str) -> List[Dict[str, str]]:
        """
        Extract aged receivables invoice rows and create multiple records
        
        Args:
            text (str): Text containing aged receivables data
            
        Returns:
            List[Dict[str, str]]: List of extracted invoice data
        """
        logger.info(f"Extracting rows from text: {text[:300]}...")
        lines = text.split('\n')
        invoice_rows = []
        header_data = {}
        
        # Extract header information
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract company name
            if 'alpha pro' in line.lower() or 'consulting' in line.lower():
                header_data['company name'] = line
            
            # Extract customer name
            elif 'ward' in line.lower() and 'decoration' in line.lower():
                header_data['customer name'] = line
        
        # Parse each invoice row
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this is an invoice row
            if self._is_invoice_row_aged(line):
                row_data = self._parse_invoice_row_aged(line)
                if row_data:
                    # Add header data to each row
                    row_data.update(header_data)
                    invoice_rows.append(row_data)
        
        logger.info(f"Extracted {len(invoice_rows)} aged receivables rows")
        return invoice_rows
    
    def _is_invoice_row_aged(self, line: str) -> bool:
        """
        Check if a line represents an invoice row in aged receivables
        
        Args:
            line (str): Text line to check
            
        Returns:
            bool: True if this looks like an invoice row
        """
        # Skip header rows and separators
        skip_keywords = ['total', 'ageing', 'aged receivables', 'invoice date', 'due date', 'invoice number', '---', 'company name:', 'customer name:']
        line_lower = line.lower()
        if any(keyword in line_lower for keyword in skip_keywords):
            return False
        
        # Check for ROW indicators
        if 'row' in line_lower and any(char.isdigit() for char in line):
            return True
        
        # Check for invoice number pattern
        if 'invoice no:' in line_lower and 'inv-' in line_lower:
            return True
        
        # Check for amount pattern
        if 'invoice amount:' in line_lower and ('(' in line and ')' in line):
            return True
        
        # Check for description pattern
        if 'description:' in line_lower:
            return True
        
        # Original patterns for traditional format
        date_pattern = r'\d{1,2}\s+[A-Za-z]{3}\s+\d{4}'
        invoice_pattern = r'INV[-\s]?[0-9]+'
        amount_pattern = r'\d{1,3}(,\d{3})*\.\d{2}'
        
        has_date = bool(re.search(date_pattern, line))
        has_invoice = bool(re.search(invoice_pattern, line))
        has_amount = bool(re.search(amount_pattern, line))
        
        # Line is likely an invoice row if it has at least 2 of these patterns
        pattern_count = sum([has_date, has_invoice, has_amount])
        return pattern_count >= 2
    
    def _parse_invoice_row_aged(self, line: str) -> Dict[str, str]:
        """
        Parse a single aged receivables invoice row into structured data
        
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
            invoice_data['invoice date'] = dates[0]
        if len(dates) >= 2:
            invoice_data['due date'] = dates[1]
        
        # Extract invoice number
        invoice_pattern = r'(INV[-\s]?[0-9]+)'
        invoice_match = re.search(invoice_pattern, line)
        if invoice_match:
            invoice_data['invoice number'] = invoice_match.group(1)
        
        # Extract amount (look for the last amount in the line)
        amount_pattern = r'(\d{1,3}(,\d{3})*\.\d{2})'
        amounts = re.findall(amount_pattern, line)
        if amounts:
            # Use the last amount as the invoice amount
            invoice_data['total amount'] = amounts[-1]
            invoice_data['outstanding balance'] = amounts[-1]  # Same amount for aged receivables
        
        # Extract description (text between invoice number and amount)
        if invoice_match:
            desc_start = invoice_match.end()
            # Find where the amount starts
            amount_match = re.search(amount_pattern, line[desc_start:])
            if amount_match:
                desc_end = desc_start + amount_match.start()
                description = line[desc_start:desc_end].strip()
                if description:
                    invoice_data['description'] = description
        
        return invoice_data
    
    def _calculate_confidence(self, field_name: str, field_value: str, pattern: str) -> float:
        """
        Calculate confidence score for detected field
        
        Args:
            field_name (str): Name of the field
            field_value (str): Detected value
            pattern (str): Pattern that matched
            
        Returns:
            float: Confidence score (0.0 to 1.0)
        """
        base_confidence = 0.5
        
        # Boost confidence based on field type and value characteristics
        if field_name in ['email'] and '@' in field_value and '.' in field_value:
            base_confidence += 0.3
        elif field_name in ['phone', 'mobile_no', 'contact_phonenumber'] and re.search(r'\d', field_value):
            base_confidence += 0.2
        elif field_name in ['total_amount', 'outstanding_balance', 'settlement_amount'] and re.search(r'\d', field_value):
            base_confidence += 0.2
        elif field_name in ['invoice_date', 'due_date', 'installment_start_date'] and re.search(r'\d', field_value):
            base_confidence += 0.2
        elif field_name in ['invoice_number', 'account_number', 'contract_number'] and len(field_value) > 3:
            base_confidence += 0.2
        
        # Boost confidence based on pattern complexity
        if len(pattern) > 20:  # Complex pattern
            base_confidence += 0.1
        elif '?:' in pattern:  # Optional groups
            base_confidence += 0.1
        
        return min(base_confidence, 1.0)
    
    def get_field_detection_summary(self, detection_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of field detection results
        
        Args:
            detection_results (List[Dict[str, Any]]): Results from detect_fields_from_multiple_texts
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        summary = {
            'total_texts_processed': len(detection_results),
            'total_fields_detected': 0,
            'field_frequency': {},
            'average_confidence': 0.0,
            'high_confidence_fields': 0
        }
        
        all_confidences = []
        
        for result in detection_results:
            fields = result.get('fields', {})
            confidences = result.get('confidence_scores', {})
            
            summary['total_fields_detected'] += len(fields)
            
            # Count field frequency
            for field_name in fields.keys():
                summary['field_frequency'][field_name] = summary['field_frequency'].get(field_name, 0) + 1
            
            # Collect confidences
            for confidence in confidences.values():
                all_confidences.append(confidence)
                if confidence >= 0.8:
                    summary['high_confidence_fields'] += 1
        
        # Calculate average confidence
        if all_confidences:
            summary['average_confidence'] = sum(all_confidences) / len(all_confidences)
        
        return summary


if __name__ == "__main__":
    # Example usage
    detector = FieldDetector()
    
    sample_text = """
    Invoice Number: INV-2024-001
    Account Number: ACC123456
    Customer: John Smith
    Email: john.smith@example.com
    Phone: (555) 123-4567
    Invoice Date: 03/15/2024
    Due Date: 04/15/2024
    Total Amount: $5,000.00
    Payment Terms: Net 30
    Company: ABC Corporation Ltd
    Address: 123 Main St, City, State
    """
    
    result = detector.detect_fields(sample_text)
    print("Detected Fields:")
    for field, value in result['fields'].items():
        confidence = result['confidence_scores'].get(field, 0.0)
        print(f"  {field}: {value} (confidence: {confidence:.2f})")
    
    print(f"\nTotal fields detected: {result['total_fields_detected']}")
