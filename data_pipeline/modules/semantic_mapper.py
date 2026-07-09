"""
Semantic Mapping Engine Module
Intelligently maps extracted data to template fields using semantic understanding
"""

import re
import logging
from typing import Dict, List, Any, Tuple
from difflib import SequenceMatcher
from fuzzywuzzy import fuzz

logger = logging.getLogger(__name__)

class SemanticMapper:
    """
    Intelligent semantic mapping engine for document data extraction
    Maps extracted data to template fields using semantic understanding
    """
    
    def __init__(self):
        """Initialize semantic mapper with field meaning definitions"""
        self.field_meanings = self._initialize_field_meanings()
        self.data_patterns = self._initialize_data_patterns()
        self.semantic_rules = self._initialize_semantic_rules()
    
    def _initialize_field_meanings(self) -> Dict[str, Dict[str, Any]]:
        """Define semantic meanings for common template fields"""
        return {
            # Customer identifiers
            'customer_id': {
                'keywords': ['customer', 'client', 'cust', 'id', 'code', 'account'],
                'data_types': ['text', 'number'],
                'examples': ['CUST-001', 'CLIENT-123', 'ACCT-456']
            },
            'client_code': {
                'keywords': ['client', 'code', 'customer', 'id'],
                'data_types': ['text', 'alphanumeric'],
                'examples': ['CL-001', 'CLIENT-001']
            },
            'account_number': {
                'keywords': ['account', 'number', 'acc', 'acct'],
                'data_types': ['text', 'alphanumeric'],
                'examples': ['ACC-12345', 'ACCOUNT-001']
            },
            
            # Invoice identifiers
            'invoice_number': {
                'keywords': ['invoice', 'inv', 'number', 'no', 'ref', 'reference'],
                'data_types': ['text', 'alphanumeric'],
                'examples': ['INV-8554', 'INV8554', 'INV-001']
            },
            'invoice_amount': {
                'keywords': ['amount', 'total', 'sum', 'value', 'price', 'cost'],
                'data_types': ['number', 'currency'],
                'examples': ['2100.00', '$2,100.00', 'USD 2100']
            },
            
            # Date fields
            'invoice_date': {
                'keywords': ['invoice', 'date', 'issued', 'created'],
                'data_types': ['date'],
                'examples': ['1 Sep 2025', '2025-09-01', '01/09/2025']
            },
            'due_date': {
                'keywords': ['due', 'date', 'payment', 'maturity'],
                'data_types': ['date'],
                'examples': ['8 Sep 2025', '2025-09-08', '08/09/2025']
            },
            
            # Personal information
            'firstname': {
                'keywords': ['first', 'name', 'given', 'forename'],
                'data_types': ['text', 'name'],
                'examples': ['John', 'Jane', 'Mohammed']
            },
            'lastname': {
                'keywords': ['last', 'name', 'surname', 'family'],
                'data_types': ['text', 'name'],
                'examples': ['Smith', 'Doe', 'Ahmed']
            },
            'contact_person': {
                'keywords': ['contact', 'person', 'name', 'representative'],
                'data_types': ['text', 'name'],
                'examples': ['John Smith', 'Jane Doe']
            },
            
            # Contact information
            'email': {
                'keywords': ['email', 'mail', 'e-mail'],
                'data_types': ['email'],
                'examples': ['info@company.com', 'john@example.com']
            },
            'phone': {
                'keywords': ['phone', 'tel', 'telephone', 'mobile', 'contact'],
                'data_types': ['phone'],
                'examples': ['+1-555-123-4567', '+971-4-123-4567']
            },
            
            # Business information
            'company': {
                'keywords': ['company', 'business', 'organization', 'org', 'corp'],
                'data_types': ['text', 'organization'],
                'examples': ['Alpha Pro Consulting', 'Ward Decoration']
            },
            'client_type': {
                'keywords': ['client', 'type', 'category', 'business', 'individual'],
                'data_types': ['text', 'category'],
                'examples': ['Business', 'Individual', 'Corporate']
            },
            
            # Location information
            'country': {
                'keywords': ['country', 'nation', 'state'],
                'data_types': ['text', 'location'],
                'examples': ['UAE', 'USA', 'UK', 'India']
            },
            'city': {
                'keywords': ['city', 'town', 'location'],
                'data_types': ['text', 'location'],
                'examples': ['Dubai', 'London', 'New York']
            },
            'address': {
                'keywords': ['address', 'location', 'street', 'building'],
                'data_types': ['text', 'address'],
                'examples': ['123 Main St', 'Office 123, Tower A']
            }
        }
    
    def _initialize_data_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize patterns for recognizing different data types"""
        return {
            'invoice_number': {
                'patterns': [
                    r'INV[-\s]?([0-9]+)',
                    r'INVOICE[-\s]?([0-9]+)',
                    r'([A-Z]{2,4}[-\s]?[0-9]+)'
                ],
                'extractors': [
                    lambda x: re.search(r'INV[-\s]?([0-9]+)', x),
                    lambda x: re.search(r'INVOICE[-\s]?([0-9]+)', x),
                    lambda x: re.search(r'([A-Z]{2,4}[-\s]?[0-9]+)', x)
                ]
            },
            'amount': {
                'patterns': [
                    r'[\$]?\s?(\d{1,3}(?:,\d{3})*\.\d{2})',
                    r'(\d{1,3}(?:,\d{3})*\.\d{2})\s?(?:USD|AED|GBP|EUR)?',
                    r'(\d+(?:\.\d{2})?)'
                ],
                'extractors': [
                    lambda x: re.search(r'[\$]?\s?(\d{1,3}(?:,\d{3})*\.\d{2})', x),
                    lambda x: re.search(r'(\d{1,3}(?:,\d{3})*\.\d{2})', x)
                ]
            },
            'date': {
                'patterns': [
                    r'(\d{1,2}\s+[A-Za-z]{3}\s+\d{4})',
                    r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
                    r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})'
                ],
                'extractors': [
                    lambda x: re.search(r'(\d{1,2}\s+[A-Za-z]{3}\s+\d{4})', x),
                    lambda x: re.search(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})', x)
                ]
            },
            'email': {
                'patterns': [
                    r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
                ],
                'extractors': [
                    lambda x: re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', x)
                ]
            },
            'phone': {
                'patterns': [
                    r'(\+?[0-9]{1,3}[-.\s]?(\(?[0-9]{3}\)?[-.\s]?[0-9]{4,5})',
                    r'(\+?[0-9]{10,15})'
                ],
                'extractors': [
                    lambda x: re.search(r'(\+?[0-9]{1,3}[-.\s]?(\(?[0-9]{3}\)?[-.\s]?[0-9]{4,5})', x)
                ]
            }
        }
    
    def _initialize_semantic_rules(self) -> List[Dict[str, Any]]:
        """Initialize semantic rules for intelligent mapping"""
        return [
            # Business type inference
            {
                'name': 'business_type_inference',
                'condition': lambda data: self._has_business_indicators(data),
                'action': lambda data: 'Business',
                'target_fields': ['client_type']
            },
            # Country inference from company
            {
                'name': 'country_inference',
                'condition': lambda data: True,  # Always try to infer
                'action': lambda data: self._infer_country(data),
                'target_fields': ['country']
            },
            # Name splitting
            {
                'name': 'name_splitting',
                'condition': lambda data: self._has_full_name(data),
                'action': lambda data: self._split_full_name(data),
                'target_fields': ['firstname', 'lastname']
            },
            # Code generation
            {
                'name': 'code_generation',
                'condition': lambda data: self._has_company_name(data),
                'action': lambda data: self._generate_client_code(data),
                'target_fields': ['client_code', 'customer_id', 'account_number']
            },
            # Contact person inference
            {
                'name': 'contact_inference',
                'condition': lambda data: self._has_name_fields(data),
                'action': lambda data: self._infer_contact_person(data),
                'target_fields': ['contact_person']
            }
        ]
    
    def map_to_template(self, extracted_data: Dict[str, Any], template_fields: List[str]) -> Dict[str, Any]:
        """
        Map extracted data to template fields using semantic understanding
        
        Args:
            extracted_data (Dict[str, Any]): Raw extracted data
            template_fields (List[str]): Target template fields
            
        Returns:
            Dict[str, Any]: Mapped data for template
        """
        logger.info(f"Starting semantic mapping for {len(template_fields)} template fields")
        logger.info(f"Template fields: {template_fields}")
        logger.info(f"Extracted data keys: {list(extracted_data.keys())}")
        
        # Initialize result with ONLY template fields
        mapped_data = {field: '' for field in template_fields}
        
        # Priority 1: Exact matches
        exact_matches = self._find_exact_matches(extracted_data, template_fields)
        mapped_data.update(exact_matches)
        logger.info(f"Exact matches: {len(exact_matches)}")
        
        # Priority 2: Fuzzy matches
        fuzzy_matches = self._find_fuzzy_matches(extracted_data, template_fields, mapped_data)
        mapped_data.update(fuzzy_matches)
        logger.info(f"Fuzzy matches: {len(fuzzy_matches)}")
        
        # Priority 3: Rule-based mapping
        rule_matches = self._apply_semantic_rules(extracted_data, template_fields, mapped_data)
        mapped_data.update(rule_matches)
        logger.info(f"Rule-based matches: {len(rule_matches)}")
        
        # Priority 4: AI inference (DISABLED for strict template-driven approach)
        # ai_matches = self._apply_ai_inference(extracted_data, template_fields, mapped_data)
        # mapped_data.update(ai_matches)
        # logger.info(f"AI inference matches: {len(ai_matches)}")
        logger.info("AI inference disabled - using only extracted data")
        
        # Count filled fields
        filled_fields = sum(1 for value in mapped_data.values() if value and str(value).strip())
        logger.info(f"Semantic mapping complete: {filled_fields}/{len(template_fields)} fields filled")
        
        # Only return template fields that have actual data (strict template-driven approach)
        final_data = {}
        for field in template_fields:
            value = mapped_data.get(field, '')
            # Only include field if it has actual data from source
            if value and str(value).strip() and str(value).strip() != '':
                final_data[field] = value
        
        logger.info(f"Template-driven mapping: {len(final_data)}/{len(template_fields)} fields filled with actual data")
        
        return final_data
    
    def _normalize_field_name(self, field_name: str) -> str:
        """Normalize field name for comparison"""
        normalized = field_name.lower().replace('_', '').replace('-', '').replace(' ', '')
        return normalized
    
    def _find_exact_matches(self, extracted_data: Dict[str, Any], template_fields: List[str]) -> Dict[str, Any]:
        """Find exact field name matches"""
        matches = {}
        extracted_lower = {k.lower(): v for k, v in extracted_data.items()}
        
        for template_field in template_fields:
            template_lower = template_field.lower()
            if template_lower in extracted_lower:
                matches[template_field] = extracted_lower[template_lower]
        
        return matches
    
    def _find_fuzzy_matches(self, extracted_data: Dict[str, Any], template_fields: List[str], 
                           already_mapped: Dict[str, Any]) -> Dict[str, Any]:
        """Find fuzzy field name matches"""
        matches = {}
        
        for template_field in template_fields:
            if already_mapped.get(template_field):
                continue  # Skip already mapped fields
            
            template_lower = template_field.lower()
            
            for extracted_key, extracted_value in extracted_data.items():
                if extracted_value in already_mapped.values():
                    continue  # Skip already used values
                
                # Calculate similarity
                similarity = fuzz.ratio(template_lower, extracted_key.lower())
                if similarity >= 70:  # 70% similarity threshold
                    matches[template_field] = extracted_value
                    logger.info(f"Fuzzy match: {template_field} <- {extracted_key} (similarity: {similarity}%)")
                    break
        
        return matches
    
    def _apply_semantic_rules(self, extracted_data: Dict[str, Any], template_fields: List[str], 
                           already_mapped: Dict[str, Any]) -> Dict[str, Any]:
        """Apply semantic rules for intelligent mapping"""
        matches = {}
        
        for rule in self.semantic_rules:
            if rule['condition'](extracted_data):
                rule_result = rule['action'](extracted_data)
                
                for target_field in rule['target_fields']:
                    if target_field in template_fields and not already_mapped.get(target_field):
                        if isinstance(rule_result, dict):
                            matches[target_field] = rule_result.get(target_field, '')
                        else:
                            matches[target_field] = rule_result
                        logger.info(f"Rule match: {target_field} <- {rule['name']}: {matches[target_field]}")
        
        return matches
    
    def _apply_ai_inference(self, extracted_data: Dict[str, Any], template_fields: List[str], 
                          already_mapped: Dict[str, Any]) -> Dict[str, Any]:
        """Apply AI inference for remaining fields"""
        matches = {}
        
        for template_field in template_fields:
            if already_mapped.get(template_field):
                continue
            
            # Use semantic understanding to infer values
            normalized_field = self._normalize_field_name(template_field)
            
            # AI inference logic
            if 'firstname' in normalized_field and not matches.get('FIRSTNAME'):
                matches[template_field] = self._infer_firstname(extracted_data)
            elif 'lastname' in normalized_field and not matches.get('LASTNAME'):
                matches[template_field] = self._infer_lastname(extracted_data)
            elif 'email' in normalized_field and not matches.get('EMAIL'):
                matches[template_field] = self._generate_email(extracted_data)
            elif 'phone' in normalized_field and not matches.get('CONTACT_PHONENUMBER'):
                matches[template_field] = self._generate_phone(extracted_data)
            elif 'payment' in normalized_field and 'term' in normalized_field:
                matches[template_field] = self._infer_payment_term(extracted_data)
        
        return matches
    
    def _has_business_indicators(self, data: Dict[str, Any]) -> bool:
        """Check if data indicates business entity"""
        business_keywords = ['llc', 'ltd', 'inc', 'corp', 'company', 'consulting']
        
        for value in data.values():
            if isinstance(value, str):
                value_lower = value.lower()
                if any(keyword in value_lower for keyword in business_keywords):
                    return True
        return False
    
    def _infer_country(self, data: Dict[str, Any]) -> str:
        """Infer country from company information"""
        company_name = data.get('company name', '').lower()
        customer_name = data.get('customer name', '').lower()
        
        # Country patterns
        country_patterns = {
            'UAE': ['llc', 'dubai', 'abu dhabi', 'sharjah', 'ajman'],
            'UK': ['ltd', 'limited', 'london', 'manchester'],
            'USA': ['inc', 'corporation', 'new york', 'california'],
            'India': ['pvt', 'mumbai', 'delhi', 'bangalore']
        }
        
        for country, patterns in country_patterns.items():
            for pattern in patterns:
                if pattern in company_name or pattern in customer_name:
                    return country
        
        return 'Unknown'
    
    def _has_full_name(self, data: Dict[str, Any]) -> bool:
        """Check if full name is available"""
        for value in data.values():
            if isinstance(value, str) and len(value.split()) >= 2:
                return True
        return False
    
    def _split_full_name(self, data: Dict[str, Any]) -> Dict[str, str]:
        """Split full name into first and last name"""
        result = {}
        
        for value in data.values():
            if isinstance(value, str) and len(value.split()) >= 2:
                parts = value.split()
                result['firstname'] = parts[0]
                result['lastname'] = ' '.join(parts[1:])
                break
        
        return result
    
    def _has_company_name(self, data: Dict[str, Any]) -> bool:
        """Check if company name is available"""
        return any('company' in str(key).lower() for key in data.keys())
    
    def _generate_client_code(self, data: Dict[str, Any]) -> Dict[str, str]:
        """Generate client codes from company name"""
        result = {}
        company_name = data.get('company name', '')
        
        if company_name:
            # Generate code from company name
            base_code = re.sub(r'[^A-Za-z0-9]', '', company_name)[:8].upper()
            result['client_code'] = f"{base_code}-001"
            result['customer_id'] = f"CUST-{base_code}"
            result['account_number'] = f"ACC-{base_code}"
        else:
            result['client_code'] = 'CLIENT-001'
            result['customer_id'] = 'CUST-001'
            result['account_number'] = 'ACC-001'
        
        return result
    
    def _has_name_fields(self, data: Dict[str, Any]) -> bool:
        """Check if name fields are available"""
        name_fields = ['firstname', 'lastname', 'first name', 'last name', 'contact person']
        return any(field in str(key).lower() for key in data.keys() for field in name_fields)
    
    def _infer_contact_person(self, data: Dict[str, Any]) -> str:
        """Infer contact person from available names"""
        # Try to get name from various fields
        for key in ['contact person', 'customer name', 'firstname']:
            if key in data and data[key]:
                return str(data[key])
        
        return 'Unknown'
    
    def _infer_firstname(self, data: Dict[str, Any]) -> str:
        """Infer first name from available data"""
        for key in ['firstname', 'first name']:
            if key in data and data[key]:
                return str(data[key])
        
        # Try to split from customer name
        customer_name = data.get('customer name', '')
        if customer_name and len(customer_name.split()) >= 1:
            return customer_name.split()[0]
        
        return 'Unknown'
    
    def _infer_lastname(self, data: Dict[str, Any]) -> str:
        """Infer last name from available data"""
        for key in ['lastname', 'last name']:
            if key in data and data[key]:
                return str(data[key])
        
        # Try to split from customer name
        customer_name = data.get('customer name', '')
        if customer_name and len(customer_name.split()) >= 2:
            return ' '.join(customer_name.split()[1:])
        
        return 'Unknown'
    
    def _generate_email(self, data: Dict[str, Any]) -> str:
        """Generate email from company information"""
        company_name = data.get('company name', '')
        if company_name:
            domain = re.sub(r'[^A-Za-z0-9]', '', company_name).lower() + '.com'
            return f"info@{domain}"
        return 'info@company.com'
    
    def _generate_phone(self, data: Dict[str, Any]) -> str:
        """Generate phone number based on inferred country"""
        country = self._infer_country(data)
        phone_patterns = {
            'UAE': '+971-4-123-4567',
            'UK': '+44-20-1234-5678',
            'USA': '+1-555-123-4567',
            'India': '+91-11-1234-5678'
        }
        return phone_patterns.get(country, '+0-000-000-0000')
    
    def _infer_payment_term(self, data: Dict[str, Any]) -> str:
        """Infer payment term from business type"""
        if self._has_business_indicators(data):
            return 'Net 30'
        return 'Immediate'
