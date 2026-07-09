"""
Entity Detector Module
Detect symbols, entities, and structured information from text
"""

import re
import logging
from typing import Dict, List, Any, Optional
import spacy

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EntityDetector:
    """Detect symbols, entities, and structured information from text"""
    
    def __init__(self):
        """Initialize Entity Detector"""
        self.nlp = None
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("Loaded spaCy NLP model")
        except OSError:
            logger.warning("spaCy model not found - using basic pattern matching")
        
        # Symbol patterns
        self.symbol_patterns = {
            'currency': [
                r'\$\s*[\d,]+\.?\d*',
                r'[\d,]+\.?\d*\s*\$',
                r'[\d,]+\.?\d*\s*(?:USD|EUR|GBP|CAD|AUD)',
                r'(?:USD|EUR|GBP|CAD|AUD)\s*[\d,]+\.?\d*',
                r'€\s*[\d,]+\.?\d*',
                r'[\d,]+\.?\d*\s*€',
                r'£\s*[\d,]+\.?\d*',
                r'[\d,]+\.?\d*\s*£'
            ],
            'percentage': [
                r'\d+\.?\d*\s*%',
                r'%\s*\d+\.?\d*',
                r'\d+\.?\d*\s*percent',
                r'\d+\.?\d*\s*per\s*cent'
            ],
            'email': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            ],
            'phone': [
                r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
                r'\b\+?\d{1,3}[-.]?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
                r'\b\d{2,4}[-.\s]?\d{2,4}[-.\s]?\d{4,6}\b'
            ],
            'reference_number': [
                r'\b(?:REF|REF#|REFERENCE)\s*:?\s*([A-Z0-9-]+)',
                r'\b([A-Z]{2,4}\d{6,10})\b',
                r'\b\d{8,12}\b'
            ],
            'date': [
                r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
                r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b',
                r'\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}\b',
                r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{2,4}\b'
            ]
        }
    
    def detect_symbols_and_entities(self, text: str) -> Dict[str, Any]:
        """
        Detect all symbols and entities in text
        
        Args:
            text (str): Input text
            
        Returns:
            Dict[str, Any]: Detected symbols and entities
        """
        results = {
            'symbols': {},
            'entities': {},
            'structured_data': {}
        }
        
        # Detect symbols
        results['symbols'] = self._detect_symbols(text)
        
        # Detect NLP entities if spaCy is available
        if self.nlp:
            results['entities'] = self._detect_nlp_entities(text)
        else:
            results['entities'] = self._detect_basic_entities(text)
        
        # Extract structured data
        results['structured_data'] = self._extract_structured_data(text)
        
        return results
    
    def _detect_symbols(self, text: str) -> Dict[str, List[str]]:
        """Detect symbols in text"""
        symbols = {}
        
        for symbol_type, patterns in self.symbol_patterns.items():
            matches = []
            for pattern in patterns:
                try:
                    found = re.findall(pattern, text, re.IGNORECASE)
                    matches.extend(found)
                except Exception as e:
                    logger.debug(f"Pattern matching error for {symbol_type}: {str(e)}")
                    continue
            
            if matches:
                symbols[symbol_type] = list(set(matches))  # Remove duplicates
        
        return symbols
    
    def _detect_nlp_entities(self, text: str) -> Dict[str, List[str]]:
        """Detect entities using spaCy NLP"""
        entities = {
            'PERSON': [],
            'ORG': [],
            'DATE': [],
            'MONEY': [],
            'LOCATION': [],
            'EMAIL': [],
            'PHONE': []
        }
        
        try:
            doc = self.nlp(text)
            
            for ent in doc.ents:
                entity_type = ent.label_
                entity_text = ent.text.strip()
                
                if entity_type in entities:
                    entities[entity_type].append(entity_text)
            
            # Remove duplicates
            for entity_type in entities:
                entities[entity_type] = list(set(entities[entity_type]))
        
        except Exception as e:
            logger.warning(f"NLP entity detection failed: {str(e)}")
        
        return entities
    
    def _detect_basic_entities(self, text: str) -> Dict[str, List[str]]:
        """Detect entities using basic patterns (fallback)"""
        entities = {
            'PERSON': [],
            'ORG': [],
            'DATE': [],
            'MONEY': [],
            'LOCATION': [],
            'EMAIL': [],
            'PHONE': []
        }
        
        # Person names (simple pattern)
        person_pattern = r'\b[A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b'
        entities['PERSON'] = list(set(re.findall(person_pattern, text)))
        
        # Organizations (simple pattern)
        org_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:Inc|Ltd|LLC|Corp|Company|Co|Limited))?\b'
        entities['ORG'] = list(set(re.findall(org_pattern, text)))
        
        # Dates (from symbol patterns)
        entities['DATE'] = list(set(re.findall(self.symbol_patterns['date'][0], text)))
        
        # Money (from symbol patterns)
        money_matches = []
        for pattern in self.symbol_patterns['currency']:
            money_matches.extend(re.findall(pattern, text, re.IGNORECASE))
        entities['MONEY'] = list(set(money_matches))
        
        # Emails and phones (from symbol patterns)
        entities['EMAIL'] = list(set(re.findall(self.symbol_patterns['email'][0], text)))
        entities['PHONE'] = list(set(re.findall(self.symbol_patterns['phone'][0], text)))
        
        return entities
    
    def _extract_structured_data(self, text: str) -> Dict[str, Any]:
        """Extract structured data from text"""
        structured = {}
        
        # Extract all monetary values
        currency_values = []
        for pattern in self.symbol_patterns['currency']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # Extract numeric value
                numeric_match = re.search(r'[\d,]+\.?\d*', str(match))
                if numeric_match:
                    value = float(numeric_match.group().replace(',', ''))
                    currency_values.append(value)
        
        if currency_values:
            structured['monetary_values'] = currency_values
            structured['total_amount'] = max(currency_values)
            structured['currency_count'] = len(currency_values)
        
        # Extract all dates
        dates = []
        for pattern in self.symbol_patterns['date']:
            matches = re.findall(pattern, text)
            dates.extend(matches)
        
        if dates:
            structured['dates'] = list(set(dates))
            structured['date_count'] = len(dates)
        
        # Extract contact information
        emails = re.findall(self.symbol_patterns['email'][0], text)
        phones = re.findall(self.symbol_patterns['phone'][0], text)
        
        if emails:
            structured['emails'] = list(set(emails))
        if phones:
            structured['phones'] = list(set(phones))
        
        # Extract reference numbers
        ref_numbers = []
        for pattern in self.symbol_patterns['reference_number']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            ref_numbers.extend(matches)
        
        if ref_numbers:
            structured['reference_numbers'] = list(set(ref_numbers))
        
        return structured
    
    def get_detection_summary(self, detection_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get summary of detection results
        
        Args:
            detection_results (Dict[str, Any]): Results from detect_symbols_and_entities
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        summary = {
            'total_symbols': 0,
            'total_entities': 0,
            'symbol_types': list(detection_results['symbols'].keys()),
            'entity_types': list(detection_results['entities'].keys()),
            'symbol_counts': {},
            'entity_counts': {}
        }
        
        # Count symbols
        for symbol_type, matches in detection_results['symbols'].items():
            count = len(matches) if matches else 0
            summary['symbol_counts'][symbol_type] = count
            summary['total_symbols'] += count
        
        # Count entities
        for entity_type, entities in detection_results['entities'].items():
            count = len(entities) if entities else 0
            summary['entity_counts'][entity_type] = count
            summary['total_entities'] += count
        
        return summary


if __name__ == "__main__":
    # Example usage
    detector = EntityDetector()
    
    sample_text = """
    Invoice #INV-2024-001
    Customer: Alpha Pro Partners Ltd
    Contact: John Smith
    Email: john.smith@alphapartners.com
    Phone: (555) 123-4567
    Amount: $5,000.00
    Due Date: 03/15/2024
    Payment Terms: Net 30
    """
    
    results = detector.detect_symbols_and_entities(sample_text)
    summary = detector.get_detection_summary(results)
    
    print("Detection Results:")
    print(f"Symbols found: {results['symbols']}")
    print(f"Entities found: {results['entities']}")
    print(f"Structured data: {results['structured_data']}")
    print(f"Summary: {summary}")
