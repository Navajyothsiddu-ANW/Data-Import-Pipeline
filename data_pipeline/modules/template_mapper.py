"""
Template Mapper Module
Maps raw column names to template column names and ensures template compliance
"""

import pandas as pd
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TemplateMapper:
    """Maps raw data columns to template columns and ensures template compliance"""
    
    def __init__(self, config_path: str = "config/column_mapping.json"):
        """
        Initialize TemplateMapper with configuration file
        
        Args:
            config_path (str): Path to column mapping configuration file
        """
        self.config_path = Path(config_path)
        self.column_mappings = {}
        self.required_columns = []
        self.load_mappings()
    
    def load_mappings(self):
        """Load column mappings from configuration file"""
        try:
            if not self.config_path.exists():
                logger.error(f"Configuration file not found: {self.config_path}")
                return
                
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.column_mappings = config.get('column_mappings', {})
                self.required_columns = config.get('required_columns', [])
                
            logger.info(f"Loaded {len(self.column_mappings)} column mappings")
            logger.info(f"Required columns: {len(self.required_columns)}")
            
        except Exception as e:
            logger.error(f"Error loading configuration file: {str(e)}")
    
    def map_dataframe_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Map DataFrame columns to template columns
        
        Args:
            df (pd.DataFrame): Input DataFrame with raw column names
            
        Returns:
            pd.DataFrame: DataFrame with mapped column names
        """
        if df.empty:
            return df
            
        logger.info(f"Mapping columns for DataFrame with {len(df.columns)} columns")
        
        mapped_df = df.copy()
        column_mapping = {}
        
        # Map each column
        for col in df.columns:
            col_str = str(col).strip()
            
            # Direct mapping
            if col_str in self.column_mappings:
                mapped_col = self.column_mappings[col_str]
                column_mapping[col] = mapped_col
                logger.debug(f"Mapped '{col}' -> '{mapped_col}' (direct)")
                continue
            
            # Case-insensitive mapping
            for mapping_key, mapped_col in self.column_mappings.items():
                if col_str.lower() == mapping_key.lower():
                    column_mapping[col] = mapped_col
                    logger.debug(f"Mapped '{col}' -> '{mapped_col}' (case-insensitive)")
                    break
            else:
                # No mapping found, keep original column
                logger.debug(f"No mapping found for column '{col}', keeping original")
        
        # Apply column mapping
        if column_mapping:
            mapped_df = mapped_df.rename(columns=column_mapping)
            logger.info(f"Mapped {len(column_mapping)} columns")
        
        return mapped_df
    
    def filter_template_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Filter DataFrame to keep only columns that match the template
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with only template columns
        """
        if df.empty:
            return df
            
        logger.info(f"Filtering DataFrame to template columns")
        
        # Get columns that match template
        template_columns = []
        for col in df.columns:
            if col in self.required_columns:
                template_columns.append(col)
        
        # Filter DataFrame
        if template_columns:
            filtered_df = df[template_columns]
            logger.info(f"Kept {len(template_columns)} template columns: {template_columns}")
        else:
            logger.warning("No template columns found in DataFrame")
            filtered_df = pd.DataFrame()
        
        return filtered_df
    
    def ensure_required_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Ensure all required template columns exist in DataFrame
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with all required columns
        """
        if df.empty:
            # Create empty DataFrame with all required columns
            return pd.DataFrame(columns=self.required_columns)
            
        logger.info("Ensuring all required columns exist")
        
        # Create a copy to avoid modifying original
        ensured_df = df.copy()
        
        # Add missing required columns with empty values
        missing_columns = []
        for required_col in self.required_columns:
            if required_col not in ensured_df.columns:
                ensured_df[required_col] = ""
                missing_columns.append(required_col)
        
        if missing_columns:
            logger.info(f"Added {len(missing_columns)} missing columns: {missing_columns}")
        
        return ensured_df
    
    def reorder_columns_to_template(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Reorder DataFrame columns to match template order
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with columns in template order
        """
        if df.empty:
            return df
            
        logger.info("Reordering columns to match template")
        
        # Get columns that exist in both DataFrame and template
        ordered_columns = []
        for template_col in self.required_columns:
            if template_col in df.columns:
                ordered_columns.append(template_col)
        
        # Add any additional columns not in template
        for col in df.columns:
            if col not in ordered_columns:
                ordered_columns.append(col)
        
        # Reorder DataFrame
        reordered_df = df[ordered_columns]
        logger.info(f"Reordered {len(ordered_columns)} columns")
        
        return reordered_df
    
    def process_single_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Process a single DataFrame to match template requirements
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: Template-compliant DataFrame
        """
        if df.empty:
            return self.ensure_required_columns(df)
            
        logger.info(f"Processing DataFrame to match template ({len(df)} rows)")
        
        # Apply processing steps
        processed_df = self.map_dataframe_columns(df)
        processed_df = self.filter_template_columns(processed_df)
        processed_df = self.ensure_required_columns(processed_df)
        processed_df = self.reorder_columns_to_template(processed_df)
        
        logger.info(f"Template processing complete: {len(processed_df)} rows, {len(processed_df.columns)} columns")
        return processed_df
    
    def process_all_dataframes(self, dataframes: List[pd.DataFrame]) -> List[pd.DataFrame]:
        """
        Process all DataFrames to match template requirements
        
        Args:
            dataframes (List[pd.DataFrame]): List of DataFrames to process
            
        Returns:
            List[pd.DataFrame]: List of template-compliant DataFrames
        """
        processed_dataframes = []
        
        logger.info(f"Processing {len(dataframes)} DataFrames to match template")
        
        for i, df in enumerate(dataframes):
            try:
                processed_df = self.process_single_dataframe(df)
                if not processed_df.empty:
                    processed_dataframes.append(processed_df)
                    logger.info(f"Processed DataFrame {i+1}: {len(processed_df)} rows")
                else:
                    logger.warning(f"DataFrame {i+1} is empty after template processing")
                    
            except Exception as e:
                logger.error(f"Error processing DataFrame {i+1}: {str(e)}")
                continue
        
        logger.info(f"Successfully processed {len(processed_dataframes)} DataFrames")
        return processed_dataframes
    
    def get_template_structure(self) -> Dict[str, Any]:
        """
        Get the template structure information
        
        Returns:
            Dict[str, Any]: Template structure information
        """
        return {
            'required_columns': self.required_columns,
            'column_mappings': self.column_mappings,
            'total_columns': len(self.required_columns)
        }


if __name__ == "__main__":
    # Example usage
    mapper = TemplateMapper()
    
    # Create sample data
    sample_data = {
        'First Name': ['John', 'Jane'],
        'Last Name': ['Doe', 'Smith'],
        'Email': ['john@example.com', 'jane@example.com'],
        'Phone': ['123-456-7890', '987-654-3210']
    }
    
    df = pd.DataFrame(sample_data)
    print("Original DataFrame:")
    print(df)
    
    processed_df = mapper.process_single_dataframe(df)
    print("\nTemplate-compliant DataFrame:")
    print(processed_df)
    
    print("\nTemplate Structure:")
    print(mapper.get_template_structure())
