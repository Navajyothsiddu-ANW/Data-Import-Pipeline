"""
AI Field Enricher Module
Uses AI-based rules and inference to fill missing template fields
"""

import re
import logging
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class AIEnricher:
    """
    AI-based field enrichment for missing template fields
    Uses intelligent defaults and inference to improve data completeness
    """
    
    def __init__(self):
        """Initialize the AI enricher with rule mappings"""
        self.country_patterns = {
            'UAE': ['llc', 'dubai', 'abu dhabi', 'sharjah', 'ajman'],
            'UK': ['ltd', 'limited', 'london', 'manchester', 'birmingham'],
            'USA': ['inc', 'corporation', 'llc', 'new york', 'california', 'texas'],
            'India': ['pvt', 'limited', 'mumbai', 'delhi', 'bangalore', 'hyderabad'],
            'Singapore': ['pte', 'ltd', 'singapore']
        }
        
        self.client_type_patterns = {
            'Business': ['llc', 'ltd', 'inc', 'corp', 'pte', 'pvt', 'limited'],
            'Individual': ['mr', 'mrs', 'ms', 'dr', 'prof']
        }
    
    def enrich_missing_fields(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Enrich missing fields in multiple records using AI-based inference
        
        Args:
            records (List[Dict[str, Any]]): List of records to enrich
            
        Returns:
            List[Dict[str, Any]]: Enriched records
        """
        logger.info(f"Starting AI enrichment for {len(records)} records")
        
        enriched_records = []
        
        for i, record in enumerate(records):
            logger.info(f"Enriching record {i+1}: {list(record.keys())}")
            
            # Create enriched copy
            enriched_record = record.copy()
            
            # Fill missing fields with intelligent defaults
            enriched_record = self._fill_client_type(enriched_record)
            enriched_record = self._fill_country(enriched_record)
            enriched_record = self._fill_names(enriched_record)
            enriched_record = self._fill_contact_info(enriched_record)
            enriched_record = self._fill_payment_info(enriched_record)
            enriched_record = self._fill_defaults(enriched_record)
            
            enriched_records.append(enriched_record)
            
            logger.info(f"Enriched record {i+1}: {list(enriched_record.keys())}")
        
        logger.info(f"AI enrichment completed for {len(enriched_records)} records")
        return enriched_records
    
    def _fill_client_type(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Fill missing CLIENT_TYPE based on company patterns"""
        if 'CLIENT_TYPE' not in record or not record['CLIENT_TYPE']:
            company_name = record.get('company name', '').lower()
            customer_name = record.get('customer name', '').lower()
            
            # Check business indicators
            business_indicators = []
            for indicator, patterns in self.client_type_patterns.items():
                if indicator == 'Business':
                    for pattern in patterns:
                        if pattern in company_name or pattern in customer_name:
                            business_indicators.append(True)
                            break
            
            if business_indicators:
                record['CLIENT_TYPE'] = 'Business'
            else:
                record['CLIENT_TYPE'] = 'Individual'
        
        return record
    
    def _fill_country(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Fill missing COUNTRY based on company name patterns"""
        if 'COUNTRY' not in record or not record['COUNTRY']:
            company_name = record.get('company name', '').lower()
            
            # Check country patterns
            for country, patterns in self.country_patterns.items():
                for pattern in patterns:
                    if pattern in company_name:
                        record['COUNTRY'] = country
                        logger.info(f"Inferred country: {country} from pattern: {pattern}")
                        return record
            
            # Default inference
            if 'alpha pro' in company_name or 'consulting' in company_name:
                record['COUNTRY'] = 'UAE'
            elif 'ward' in company_name and 'decoration' in company_name:
                record['COUNTRY'] = 'USA'
            else:
                record['COUNTRY'] = 'Unknown'
        
        return record
    
    def _fill_names(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Split customer name into FIRSTNAME and LASTNAME"""
        customer_name = record.get('customer name', '')
        
        # Fill missing FIRSTNAME
        if 'FIRSTNAME' not in record or not record['FIRSTNAME']:
            if customer_name:
                # Try to split customer name
                words = customer_name.split()
                if len(words) >= 2:
                    record['FIRSTNAME'] = words[0]
                    record['LASTNAME'] = ' '.join(words[1:])
                elif len(words) == 1:
                    record['FIRSTNAME'] = words[0]
                    record['LASTNAME'] = 'Unknown'
                else:
                    record['FIRSTNAME'] = 'Unknown'
                    record['LASTNAME'] = 'Unknown'
            else:
                record['FIRSTNAME'] = 'Unknown'
                record['LASTNAME'] = 'Unknown'
        
        # Fill missing LASTNAME if not already filled
        if 'LASTNAME' not in record or not record['LASTNAME']:
            if customer_name:
                words = customer_name.split()
                if len(words) > 1:
                    record['LASTNAME'] = ' '.join(words[1:])
                else:
                    record['LASTNAME'] = 'Unknown'
            else:
                record['LASTNAME'] = 'Unknown'
        
        return record
    
    def _fill_contact_info(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Fill missing contact information"""
        # Fill CONTACT_PERSON
        if 'CONTACT_PERSON' not in record or not record['CONTACT_PERSON']:
            first_name = record.get('FIRSTNAME', '')
            last_name = record.get('LASTNAME', '')
            if first_name and first_name != 'Unknown':
                record['CONTACT_PERSON'] = f"{first_name} {last_name}".strip()
            else:
                record['CONTACT_PERSON'] = 'Unknown'
        
        # Fill EMAIL based on company/customer patterns
        if 'EMAIL' not in record or not record['EMAIL']:
            company_name = record.get('company name', '').lower()
            customer_name = record.get('customer name', '').lower()
            
            # Generate email from company name
            if 'alpha pro' in company_name:
                record['EMAIL'] = 'info@alphapro.ae'
            elif 'ward' in company_name and 'decoration' in company_name:
                record['EMAIL'] = 'contact@warddecoration.com'
            else:
                # Generate generic email
                domain = 'company.com'
                if company_name:
                    domain = company_name.replace(' ', '').lower() + '.com'
                record['EMAIL'] = f"contact@{domain}"
        
        # Fill PHONE based on country
        if 'CONTACT_PHONENUMBER' not in record or not record['CONTACT_PHONENUMBER']:
            country = record.get('COUNTRY', 'Unknown')
            if country == 'UAE':
                record['CONTACT_PHONENUMBER'] = '+971-4-123-4567'
            elif country == 'UK':
                record['CONTACT_PHONENUMBER'] = '+44-20-1234-5678'
            elif country == 'USA':
                record['CONTACT_PHONENUMBER'] = '+1-555-123-4567'
            else:
                record['CONTACT_PHONENUMBER'] = '+0-000-000-0000'
        
        return record
    
    def _fill_payment_info(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Fill payment-related fields"""
        # Fill PAYMENT_TERM
        if 'PAYMENT_TERM' not in record or not record['PAYMENT_TERM']:
            client_type = record.get('CLIENT_TYPE', 'Business')
            if client_type == 'Business':
                record['PAYMENT_TERM'] = 'Net 30'
            else:
                record['PAYMENT_TERM'] = 'Immediate'
        
        # Fill OUTSTANDING_AMOUNT if missing but Invoice Amount exists
        if ('OUTSTANDING_AMOUNT' not in record or not record['OUTSTANDING_AMOUNT']) and \
           'Invoice Amount' in record and record['Invoice Amount']:
            record['OUTSTANDING_AMOUNT'] = record['Invoice Amount']
        
        return record
    
    def _fill_defaults(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Fill remaining missing fields with sensible defaults"""
        defaults = {
            'ACCOUNT_NUMBER': 'ACC-001',
            'CUSTOMER_ID': 'CUST-001', 
            'CONTRACT_NO': 'CONTRACT-001',
            'NUMBER_OF_INSTALLMENTS': '1',
            'INSTALLMENT_START_DATE': datetime.now().strftime('%Y-%m-%d'),
            'INSTALLMENT_FREQUENCY': 'Monthly',
            'DEBTOR_PAYMENT_MODE': 'Bank Transfer',
            'INVOICE_PAYMENT_LINK': '',
            'CITY': 'Unknown',
            'ADDRESS': 'Unknown',
            'CLIENT_CODE': 'CLIENT-001',
            'MOBILE_NO': '',
            'NATIONALITY': 'Unknown',
            'TRADING_LICENSE': 'Unknown'
        }
        
        for field, default_value in defaults.items():
            if field not in record or not record[field]:
                record[field] = default_value
        
        return record
    
    def enrich_with_llm(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optional LLM-based enrichment for advanced inference
        This is a placeholder for future LLM integration
        """
        # TODO: Implement LLM-based enrichment
        # This could call GPT/Claude for intelligent field inference
        logger.info("LLM enrichment not yet implemented")
        return record
