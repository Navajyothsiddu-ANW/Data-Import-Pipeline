"""
Document Classifier Module
Classify documents based on extracted content using keyword detection and NLP
"""

import re
import logging
from typing import List, Dict, Any, Optional
from collections import Counter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentClassifier:
    """Classify documents based on content analysis"""
    
    def __init__(self):
        """Initialize the Document Classifier"""
        self.document_types = {
            'invoice': self._get_invoice_keywords(),
            'statement': self._get_statement_keywords(),
            'email': self._get_email_keywords(),
            'contract': self._get_contract_keywords(),
            'generic': []
        }
        
        # Classification weights for different keyword types
        self.keyword_weights = {
            'strong': 3.0,
            'medium': 2.0,
            'weak': 1.0
        }
    
    def _get_invoice_keywords(self) -> Dict[str, str]:
        """Get invoice-related keywords"""
        return {
            'strong': ['invoice number', 'invoice #', 'invoice no', 'invoice date', 'due date', 'total amount', 'subtotal', 'tax', 'vat'],
            'medium': ['bill', 'invoice', 'amount due', 'payment terms', 'po number', 'purchase order'],
            'weak': ['due', 'amount', 'total', 'payment', 'balance']
        }
    
    def _get_statement_keywords(self) -> Dict[str, str]:
        """Get statement-related keywords"""
        return {
            'strong': ['statement of account', 'account statement', 'balance sheet', 'opening balance', 'closing balance'],
            'medium': ['statement', 'account balance', 'transaction history', 'ledger', 'account summary'],
            'weak': ['balance', 'transactions', 'debits', 'credits', 'account']
        }
    
    def _get_email_keywords(self) -> Dict[str, str]:
        """Get email-related keywords"""
        return {
            'strong': ['subject:', 'from:', 'to:', 'date:', 'cc:', 'bcc:', 'reply-to:'],
            'medium': ['dear', 'regards', 'sincerely', 'best regards', 'email:', 'sent from my'],
            'weak': ['hello', 'hi', 'thank you', 'please', 'message']
        }
    
    def _get_contract_keywords(self) -> Dict[str, str]:
        """Get contract-related keywords"""
        return {
            'strong': ['agreement', 'contract', 'terms and conditions', 'legal agreement', 'binding agreement'],
            'medium': ['terms', 'conditions', 'party', 'obligations', 'liability', 'indemnity'],
            'weak': ['agreed', 'signed', 'effective date', 'termination', 'breach']
        }
    
    def classify_document(self, text_content: List[str]) -> Dict[str, Any]:
        """
        Classify document based on text content
        
        Args:
            text_content (List[str]): List of text sections from document
            
        Returns:
            Dict[str, Any]: Classification results
        """
        if not text_content:
            return {'document_type': 'generic', 'confidence': 0.0, 'reasoning': 'No text content found'}
        
        # Combine all text for analysis
        combined_text = ' '.join(text_content).lower()
        
        # Calculate scores for each document type
        scores = {}
        reasoning = {}
        
        for doc_type, keywords in self.document_types.items():
            if doc_type == 'generic':
                continue
                
            score, matched_keywords = self._calculate_score(combined_text, keywords)
            scores[doc_type] = score
            reasoning[doc_type] = matched_keywords
        
        # Determine the best match
        if not scores or max(scores.values()) == 0:
            return {
                'document_type': 'generic',
                'confidence': 0.0,
                'reasoning': 'No specific document type detected',
                'all_scores': scores
            }
        
        best_type = max(scores, key=scores.get)
        confidence = self._normalize_confidence(scores[best_type])
        
        # If confidence is too low, classify as generic
        if confidence < 0.3:
            best_type = 'generic'
            confidence = 0.0
        
        return {
            'document_type': best_type,
            'confidence': confidence,
            'reasoning': reasoning.get(best_type, []),
            'all_scores': scores
        }
    
    def _calculate_score(self, text: str, keywords: Dict[str, List[str]]) -> tuple:
        """
        Calculate classification score based on keyword matches
        
        Args:
            text (str): Combined text content
            keywords (Dict[str, List[str]]): Keywords with weights
            
        Returns:
            tuple: (score, matched_keywords)
        """
        score = 0.0
        matched_keywords = []
        
        for weight_type, keyword_list in keywords.items():
            weight = self.keyword_weights.get(weight_type, 1.0)
            
            for keyword in keyword_list:
                if keyword.lower() in text:
                    score += weight
                    matched_keywords.append(keyword)
        
        return score, matched_keywords
    
    def _normalize_confidence(self, score: float) -> float:
        """
        Normalize score to confidence value between 0 and 1
        
        Args:
            score (float): Raw classification score
            
        Returns:
            float: Normalized confidence value
        """
        # Simple normalization - this could be improved with training data
        max_possible_score = 10.0  # Adjust based on testing
        return min(score / max_possible_score, 1.0)
    
    def classify_multiple_documents(self, documents_text: List[List[str]]) -> List[Dict[str, Any]]:
        """
        Classify multiple documents
        
        Args:
            documents_text (List[List[str]]): List of text content for each document
            
        Returns:
            List[Dict[str, Any]]: Classification results for each document
        """
        results = []
        
        for i, text_content in enumerate(documents_text):
            classification = self.classify_document(text_content)
            classification['document_index'] = i
            results.append(classification)
        
        return results
    
    def get_classification_summary(self, classifications: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of classification results
        
        Args:
            classifications (List[Dict[str, Any]]): Classification results
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        if not classifications:
            return {'total_documents': 0, 'type_distribution': {}, 'average_confidence': 0.0}
        
        # Count document types
        type_counts = Counter([c['document_type'] for c in classifications])
        
        # Calculate average confidence
        confidences = [c['confidence'] for c in classifications if c['confidence'] > 0]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return {
            'total_documents': len(classifications),
            'type_distribution': dict(type_counts),
            'average_confidence': avg_confidence,
            'high_confidence_docs': len([c for c in classifications if c['confidence'] > 0.7]),
            'medium_confidence_docs': len([c for c in classifications if 0.3 <= c['confidence'] <= 0.7]),
            'low_confidence_docs': len([c for c in classifications if c['confidence'] < 0.3])
        }
    
    def add_custom_keywords(self, document_type: str, keywords: Dict[str, List[str]]):
        """
        Add custom keywords for a document type
        
        Args:
            document_type (str): Type of document
            keywords (Dict[str, List[str]]): Keywords with weight categories
        """
        if document_type not in self.document_types:
            self.document_types[document_type] = {}
        
        self.document_types[document_type].update(keywords)
        logger.info(f"Added custom keywords for {document_type}")
    
    def train_from_examples(self, examples: Dict[str, List[str]]):
        """
        Train classifier from example documents
        
        Args:
            examples (Dict[str, List[str]]): Dictionary of document type to example texts
        """
        logger.info("Training classifier from examples...")
        
        # This is a simple implementation - could be enhanced with machine learning
        for doc_type, example_texts in examples.items():
            # Extract common keywords from examples
            all_text = ' '.join(example_texts).lower()
            
            # Find common words/phrases that might be good keywords
            words = re.findall(r'\b\w+\b', all_text)
            word_freq = Counter(words)
            
            # Add most frequent words as keywords (simple approach)
            common_words = [word for word, freq in word_freq.most_common(10) if len(word) > 3]
            
            if common_words:
                custom_keywords = {'medium': common_words}
                self.add_custom_keywords(doc_type, custom_keywords)
                logger.info(f"Added {len(common_words)} keywords for {doc_type}")


if __name__ == "__main__":
    # Example usage
    classifier = DocumentClassifier()
    
    # Test with sample texts
    invoice_text = ["Invoice #12345", "Due Date: 2024-01-15", "Total Amount: $1,000.00"]
    email_text = ["Subject: Meeting Update", "From: john@example.com", "Dear Team,"]
    
    # Classify documents
    invoice_result = classifier.classify_document(invoice_text)
    email_result = classifier.classify_document(email_text)
    
    print("Invoice Classification:")
    print(f"Type: {invoice_result['document_type']}")
    print(f"Confidence: {invoice_result['confidence']:.2f}")
    print(f"Reasoning: {invoice_result['reasoning']}")
    
    print("\nEmail Classification:")
    print(f"Type: {email_result['document_type']}")
    print(f"Confidence: {email_result['confidence']:.2f}")
    print(f"Reasoning: {email_result['reasoning']}")
