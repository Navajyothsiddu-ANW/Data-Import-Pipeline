"""
Data Parser Module
Combine extracted fields into structured rows for AI-powered pipeline
"""

import pandas as pd
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataParser:
    """Parse and structure extracted data from AI-powered extraction"""
    
    def __init__(self):
        """Initialize the Data Parser"""
        pass
    
    def create_structured_records(self, 
                                 extracted_fields_list: List[Dict[str, Any]], 
                                 classifications_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Combine extracted fields and classifications into structured records
        
        Args:
            extracted_fields_list (List[Dict[str, Any]]): Extracted fields from AI extractor
            classifications_list (List[Dict[str, Any]]): Document classifications
            
        Returns:
            List[Dict[str, Any]]: Structured records
        """
        structured_records = []
        
        # Ensure we have matching counts
        num_records = min(len(extracted_fields_list), len(classifications_list))
        
        for i in range(num_records):
            try:
                # Get fields and classification for this document
                fields = extracted_fields_list[i] if i < len(extracted_fields_list) else {}
                classification = classifications_list[i] if i < len(classifications_list) else {}
                
                # Create structured record
                record = self._create_single_record(fields, classification)
                structured_records.append(record)
                
            except Exception as e:
                logger.error(f"Error creating structured record {i}: {str(e)}")
                continue
        
        logger.info(f"Created {len(structured_records)} structured records")
        return structured_records
    
    def _create_single_record(self, 
                            extracted_fields: Dict[str, Any], 
                            classification: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a single structured record
        
        Args:
            extracted_fields (Dict[str, Any]): Fields from AI extractor
            classification (Dict[str, Any]): Document classification
            
        Returns:
            Dict[str, Any]: Structured record
        """
        # Start with extracted fields
        record = {}
        
        # Add basic fields from extraction
        if isinstance(extracted_fields, dict):
            if 'extracted_fields' in extracted_fields:
                record.update(extracted_fields['extracted_fields'])
            else:
                record.update(extracted_fields)
        
        # Add classification information
        record['document_type'] = classification.get('document_type', 'generic')
        record['classification_confidence'] = classification.get('confidence', 0.0)
        
        # Add metadata
        record['extraction_timestamp'] = datetime.now().isoformat()
        record['record_id'] = f"REC_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(record)}"
        
        # Ensure all required fields exist with empty values
        required_fields = [
            'document_type', 'customer_name', 'invoice_number', 'invoice_date', 
            'due_date', 'total_amount', 'outstanding_balance', 'email', 
            'phone_number', 'company_name', 'address', 'account_number',
            'contract_number', 'payment_term', 'payment_mode'
        ]
        
        for field in required_fields:
            if field not in record:
                record[field] = ""
        
        return record
    
    def parse_dataframes_to_records(self, dataframes: List[pd.DataFrame]) -> List[Dict[str, Any]]:
        """
        Parse DataFrames into structured records
        
        Args:
            dataframes (List[pd.DataFrame]): DataFrames to parse
            
        Returns:
            List[Dict[str, Any]]: Structured records
        """
        records = []
        
        for df in dataframes:
            if df.empty:
                continue
            
            try:
                # Convert each row to a record
                for _, row in df.iterrows():
                    record = row.to_dict()
                    record['document_type'] = 'generic'  # Default type
                    record['extraction_timestamp'] = datetime.now().isoformat()
                    record['record_id'] = f"REC_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(records)}"
                    records.append(record)
                    
            except Exception as e:
                logger.error(f"Error parsing DataFrame: {str(e)}")
                continue
        
        logger.info(f"Parsed {len(records)} records from {len(dataframes)} DataFrames")
        return records
    
    def combine_ai_and_dataframe_results(self, 
                                       ai_results: List[Dict[str, Any]], 
                                       dataframe_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Combine AI extraction results with DataFrame records
        
        Args:
            ai_results (List[Dict[str, Any]]): AI extraction results
            dataframe_records (List[Dict[str, Any]]): DataFrame parsed records
            
        Returns:
            List[Dict[str, Any]]: Combined records
        """
        combined_records = []
        
        # Add AI results first (they're more structured)
        for ai_result in ai_results:
            if isinstance(ai_result, dict):
                record = ai_result.copy()
                record['extraction_method'] = 'ai'
                combined_records.append(record)
        
        # Add DataFrame records
        for df_record in dataframe_records:
            record = df_record.copy()
            record['extraction_method'] = 'dataframe'
            combined_records.append(record)
        
        logger.info(f"Combined {len(ai_results)} AI results and {len(dataframe_records)} DataFrame records")
        return combined_records
    
    def create_final_dataframe(self, structured_records: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Create final DataFrame from structured records
        
        Args:
            structured_records (List[Dict[str, Any]]): Structured records
            
        Returns:
            pd.DataFrame: Final DataFrame
        """
        if not structured_records:
            logger.warning("No structured records to convert to DataFrame")
            return pd.DataFrame()
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame(structured_records)
            
            # Ensure consistent column types
            df = self._normalize_dataframe_columns(df)
            
            logger.info(f"Created final DataFrame with {len(df)} rows and {len(df.columns)} columns")
            return df
            
        except Exception as e:
            logger.error(f"Error creating final DataFrame: {str(e)}")
            return pd.DataFrame()
    
    def _normalize_dataframe_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize DataFrame columns for consistency
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: Normalized DataFrame
        """
        # Convert all columns to strings first
        for col in df.columns:
            df[col] = df[col].astype(str)
        
        # Handle specific column normalizations
        numeric_columns = ['total_amount', 'outstanding_balance', 'classification_confidence']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        date_columns = ['invoice_date', 'due_date', 'extraction_timestamp']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        return df
    
    def get_parsing_summary(self, structured_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of parsing results
        
        Args:
            structured_records (List[Dict[str, Any]]): Structured records
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        if not structured_records:
            return {'total_records': 0, 'field_coverage': {}, 'document_types': {}}
        
        # Calculate field coverage
        field_counts = {}
        document_types = {}
        
        for record in structured_records:
            # Count document types
            doc_type = record.get('document_type', 'generic')
            document_types[doc_type] = document_types.get(doc_type, 0) + 1
            
            # Count non-empty fields
            for field_name, value in record.items():
                if value and str(value).strip() and str(value) != 'nan':
                    field_counts[field_name] = field_counts.get(field_name, 0) + 1
        
        # Calculate coverage percentages
        total_records = len(structured_records)
        field_coverage = {}
        
        for field_name, count in field_counts.items():
            field_coverage[field_name] = {
                'count': count,
                'coverage': (count / total_records) * 100
            }
        
        return {
            'total_records': total_records,
            'field_coverage': field_coverage,
            'document_types': document_types,
            'unique_fields': len(field_counts)
        }


if __name__ == "__main__":
    # Example usage
    parser = DataParser()
    
    # Test with sample data
    sample_ai_results = [
        {
            'extracted_fields': {
                'customer_name': 'ABC Corporation',
                'invoice_number': 'INV-001',
                'total_amount': '1000.00'
            },
            'confidence_scores': {
                'customer_name': 0.8,
                'invoice_number': 0.9,
                'total_amount': 0.7
            }
        }
    ]
    
    sample_classifications = [
        {
            'document_type': 'invoice',
            'confidence': 0.85
        }
    ]
    
    # Create structured records
    records = parser.create_structured_records(sample_ai_results, sample_classifications)
    
    # Create final DataFrame
    df = parser.create_final_dataframe(records)
    
    print(f"Created DataFrame with {len(df)} rows and {len(df.columns)} columns")
    print(df.head())
