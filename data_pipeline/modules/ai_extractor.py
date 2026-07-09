"""
AI Extractor Module
Self-learning document field extraction using NLP and transformer models
"""

import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime

# Try to import AI libraries
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logging.warning("spaCy not available - AI features will be limited")

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available - using basic NLP only")

import logging
logger = logging.getLogger(__name__)


class AIExtractor:
    """Self-learning AI-powered field extractor"""
    
    def __init__(self, learned_patterns_file: str = "config/learned_patterns.json"):
        """
        Initialize the AI Extractor
        
        Args:
            learned_patterns_file (str): Path to learned patterns file
        """
        self.learned_patterns_file = Path(learned_patterns_file)
        self.learned_patterns = self._load_learned_patterns()
        
        # Initialize NLP models
        self.nlp_model = None
        self.ner_pipeline = None
        
        if SPACY_AVAILABLE:
            try:
                self.nlp_model = spacy.load("en_core_web_sm")
                logger.info("Loaded spaCy NLP model")
            except OSError:
                logger.warning("spaCy model not found - run: python -m spacy download en_core_web_sm")
        
        if TRANSFORMERS_AVAILABLE:
            try:
                self.ner_pipeline = pipeline(
                    "ner",
                    model="dbmdz/bert-large-cased-finetuned-conll03-english",
                    aggregation_strategy="simple"
                )
                logger.info("Loaded transformer NER model")
            except Exception as e:
                logger.warning(f"Could not load transformer model: {str(e)}")
        
        # Field mapping for entity types
        self.entity_field_mapping = {
            'PERSON': ['customer name', 'first name', 'last name', 'contact person'],
            'ORG': ['company name', 'organization', 'client'],
            'DATE': ['invoice date', 'due date', 'date', 'installment start date'],
            'MONEY': ['total amount', 'outstanding balance', 'currency', 'settlement amount'],
            'LOCATION': ['address', 'city', 'country'],
            'EMAIL': ['email'],
            'PHONE': ['phone', 'contact phone number', 'mobile no']
        }
    
    def _load_learned_patterns(self) -> Dict[str, Any]:
        """Load previously learned patterns"""
        if self.learned_patterns_file.exists():
            try:
                with open(self.learned_patterns_file, 'r', encoding='utf-8') as f:
                    patterns = json.load(f)
                logger.info(f"Loaded {len(patterns)} learned patterns")
                return patterns
            except Exception as e:
                logger.error(f"Error loading learned patterns: {str(e)}")
        
        return {
            'field_patterns': {},
            'entity_patterns': {},
            'context_patterns': {},
            'last_updated': None
        }
    
    def _save_learned_patterns(self):
        """Save learned patterns to file"""
        try:
            self.learned_patterns['last_updated'] = datetime.now().isoformat()
            
            # Ensure directory exists
            self.learned_patterns_file.parent.mkdir(exist_ok=True)
            
            with open(self.learned_patterns_file, 'w', encoding='utf-8') as f:
                json.dump(self.learned_patterns, f, indent=2)
            
            logger.info(f"Saved {len(self.learned_patterns['field_patterns'])} learned patterns")
        except Exception as e:
            logger.error(f"Error saving learned patterns: {str(e)}")
    
    def extract_with_ai(self, text_content: List[str], document_type: str = "generic") -> Dict[str, Any]:
        """
        Extract fields using AI methods
        
        Args:
            text_content (List[str]): Text content from document
            document_type (str): Type of document
            
        Returns:
            Dict[str, Any]: Extracted fields and confidence scores
        """
        extracted_fields = {}
        confidence_scores = {}
        
        # Combine all text for analysis
        combined_text = ' '.join(text_content)
        
        # Method 1: Apply learned patterns
        learned_fields = self._apply_learned_patterns(combined_text, document_type)
        extracted_fields.update(learned_fields)
        
        # Method 2: spaCy NER
        if self.nlp_model:
            spacy_fields = self._extract_with_spacy(combined_text)
            extracted_fields.update(spacy_fields)
        
        # Method 3: Transformer NER
        if self.ner_pipeline:
            transformer_fields = self._extract_with_transformers(combined_text)
            extracted_fields.update(transformer_fields)
        
        # Method 4: Pattern learning from this document
        self._learn_from_document(combined_text, extracted_fields, document_type)
        
        # Calculate confidence scores
        confidence_scores = self._calculate_confidence(extracted_fields, combined_text)
        
        return {
            'extracted_fields': extracted_fields,
            'confidence_scores': confidence_scores,
            'methods_used': {
                'learned_patterns': bool(learned_fields),
                'spacy_ner': self.nlp_model is not None,
                'transformer_ner': self.ner_pipeline is not None
            }
        }
    
    def _apply_learned_patterns(self, text: str, document_type: str) -> Dict[str, str]:
        """Apply previously learned patterns"""
        fields = {}
        
        field_patterns = self.learned_patterns['field_patterns'].get(document_type, {})
        field_patterns.update(self.learned_patterns['field_patterns'].get('generic', {}))
        
        for field_name, patterns in field_patterns.items():
            for pattern in patterns:
                try:
                    matches = re.findall(pattern, text, re.IGNORECASE)
                    if matches:
                        fields[field_name] = matches[0] if len(matches) == 1 else matches[0]
                        break
                except Exception as e:
                    logger.debug(f"Learned pattern error for {field_name}: {str(e)}")
                    continue
        
        return fields
    
    def _extract_with_spacy(self, text: str) -> Dict[str, str]:
        """Extract fields using spaCy NER"""
        fields = {}
        
        if not self.nlp_model:
            return fields
        
        try:
            doc = self.nlp_model(text)
            
            for ent in doc.ents:
                entity_type = ent.label_
                entity_text = ent.text.strip()
                
                # Map entity to potential fields
                if entity_type in self.entity_field_mapping:
                    potential_fields = self.entity_field_mapping[entity_type]
                    
                    # Simple heuristic: assign to first matching field
                    for field in potential_fields:
                        if field not in fields:
                            fields[field] = entity_text
                            break
        
        except Exception as e:
            logger.warning(f"spaCy extraction error: {str(e)}")
        
        return fields
    
    def _extract_with_transformers(self, text: str) -> Dict[str, str]:
        """Extract fields using transformer NER"""
        fields = {}
        
        if not self.ner_pipeline:
            return fields
        
        try:
            # Limit text length for transformer models
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
            
            entities = self.ner_pipeline(text)
            
            for entity in entities:
                entity_type = entity['entity_group']
                entity_text = entity['word'].strip()
                
                # Map entity to potential fields
                if entity_type in self.entity_field_mapping:
                    potential_fields = self.entity_field_mapping[entity_type]
                    
                    # Simple heuristic: assign to first matching field
                    for field in potential_fields:
                        if field not in fields:
                            fields[field] = entity_text
                            break
        
        except Exception as e:
            logger.warning(f"Transformer extraction error: {str(e)}")
        
        return fields
    
    def _learn_from_document(self, text: str, extracted_fields: Dict[str, str], document_type: str):
        """Learn patterns from the current document"""
        patterns_detected = {}
        
        # Look for patterns around extracted fields
        for field_name, field_value in extracted_fields.items():
            if not field_value:
                continue
            
            # Find context around the field value
            pattern_candidates = self._find_context_patterns(text, field_value)
            
            if pattern_candidates:
                patterns_detected[field_name] = pattern_candidates
        
        # Update learned patterns
        if patterns_detected:
            if document_type not in self.learned_patterns['field_patterns']:
                self.learned_patterns['field_patterns'][document_type] = {}
            
            for field_name, patterns in patterns_detected.items():
                if field_name not in self.learned_patterns['field_patterns'][document_type]:
                    self.learned_patterns['field_patterns'][document_type][field_name] = []
                
                # Add new patterns (avoid duplicates)
                for pattern in patterns:
                    if pattern not in self.learned_patterns['field_patterns'][document_type][field_name]:
                        self.learned_patterns['field_patterns'][document_type][field_name].append(pattern)
            
            logger.info(f"Learned {len(patterns_detected)} new patterns for {document_type}")
            self._save_learned_patterns()
    
    def _find_context_patterns(self, text: str, field_value: str) -> List[str]:
        """Find context patterns around a field value"""
        patterns = []
        
        # Look for the field value in the text
        value_positions = []
        start = 0
        while True:
            pos = text.find(field_value, start)
            if pos == -1:
                break
            value_positions.append(pos)
            start = pos + 1
        
        # Extract context around each occurrence
        for pos in value_positions:
            # Get context window (50 chars before and after)
            start_context = max(0, pos - 50)
            end_context = min(len(text), pos + len(field_value) + 50)
            context = text[start_context:end_context]
            
            # Try to create a pattern from context
            pattern = self._create_pattern_from_context(context, field_value)
            if pattern:
                patterns.append(pattern)
        
        return patterns
    
    def _create_pattern_from_context(self, context: str, field_value: str) -> Optional[str]:
        """Create a regex pattern from context"""
        try:
            # Simple pattern creation - look for labels before the value
            context_lower = context.lower()
            value_lower = field_value.lower()
            value_pos = context_lower.find(value_lower)
            
            if value_pos == -1:
                return None
            
            # Look for potential labels before the value
            before_text = context[:value_pos].strip()
            
            # Common label patterns
            label_patterns = [
                r'(\w+\s*:?)\s*$',
                r'(\w+\s+\w+\s*:?)\s*$',
                r'(\w+\s+#)\s*$',
                r'(\w+\s+no)\s*$'
            ]
            
            for pattern in label_patterns:
                match = re.search(pattern, before_text)
                if match:
                    label = match.group(1)
                    # Create a pattern that looks for the label followed by the value
                    return f"{re.escape(label)}\\s*([A-Z0-9\\-\\.,]+)"
            
        except Exception as e:
            logger.debug(f"Pattern creation error: {str(e)}")
        
        return None
    
    def _calculate_confidence(self, fields: Dict[str, str], text: str) -> Dict[str, float]:
        """Calculate confidence scores for extracted fields"""
        confidence_scores = {}
        
        for field_name, field_value in fields.items():
            if not field_value:
                confidence_scores[field_name] = 0.0
                continue
            
            # Simple confidence calculation based on:
            # 1. Pattern match quality
            # 2. Field value format
            # 3. Context relevance
            
            confidence = 0.5  # Base confidence
            
            # Boost confidence for well-formatted values
            if field_name in ['email'] and '@' in field_value:
                confidence += 0.3
            elif field_name in ['phone'] and re.search(r'\d', field_value):
                confidence += 0.2
            elif field_name in ['invoice_date', 'due_date'] and re.search(r'\d', field_value):
                confidence += 0.2
            elif field_name in ['total_amount', 'outstanding_balance'] and re.search(r'\d', field_value):
                confidence += 0.2
            
            # Check if value appears in learned patterns
            if self._is_from_learned_pattern(field_name, field_value):
                confidence += 0.2
            
            confidence_scores[field_name] = min(confidence, 1.0)
        
        return confidence_scores
    
    def _is_from_learned_pattern(self, field_name: str, field_value: str) -> bool:
        """Check if a field value was extracted using learned patterns"""
        # This is a simplified check - could be enhanced
        return field_name in self.learned_patterns['field_patterns'].get('generic', {})
    
    def get_learning_statistics(self) -> Dict[str, Any]:
        """Get statistics about learned patterns"""
        stats = {
            'total_patterns_learned': 0,
            'patterns_by_document_type': {},
            'patterns_by_field': {},
            'last_updated': self.learned_patterns.get('last_updated')
        }
        
        # Count patterns by document type
        for doc_type, patterns in self.learned_patterns['field_patterns'].items():
            pattern_count = sum(len(field_patterns) for field_patterns in patterns.values())
            stats['patterns_by_document_type'][doc_type] = pattern_count
            stats['total_patterns_learned'] += pattern_count
        
        # Count patterns by field
        all_patterns = self.learned_patterns['field_patterns']
        for doc_type, patterns in all_patterns.items():
            for field_name, field_patterns in patterns.items():
                if field_name not in stats['patterns_by_field']:
                    stats['patterns_by_field'][field_name] = 0
                stats['patterns_by_field'][field_name] += len(field_patterns)
        
        return stats
    
    def reset_learning(self):
        """Reset all learned patterns"""
        self.learned_patterns = {
            'field_patterns': {},
            'entity_patterns': {},
            'context_patterns': {},
            'last_updated': None
        }
        self._save_learned_patterns()
        logger.info("Reset all learned patterns")


if __name__ == "__main__":
    # Example usage
    extractor = AIExtractor()
    
    # Test with sample text
    sample_text = [
        "Invoice Number: INV-2024-001",
        "Customer: ABC Corporation Ltd",
        "Date: March 15, 2024",
        "Total Amount: $1,234.56",
        "Contact: John Smith - john@abc.com - (555) 123-4567"
    ]
    
    result = extractor.extract_with_ai(sample_text, "invoice")
    
    print("AI Extraction Results:")
    print(f"Fields extracted: {len(result['extracted_fields'])}")
    for field, value in result['extracted_fields'].items():
        confidence = result['confidence_scores'].get(field, 0.0)
        print(f"  {field}: {value} (confidence: {confidence:.2f})")
    
    print(f"\nMethods used: {result['methods_used']}")
    print(f"\nLearning statistics: {extractor.get_learning_statistics()}")
