"""
Data Transformer Module
Cleans and prepares extracted data for processing
"""

import pandas as pd
import numpy as np
import logging
import re
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataTransformer:
    """Transforms and cleans extracted data"""
    
    def __init__(self):
        """Initialize the DataTransformer"""
        pass
    
    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean a single DataFrame by removing empty rows, trimming whitespace, etc.
        
        Args:
            df (pd.DataFrame): Input DataFrame to clean
            
        Returns:
            pd.DataFrame: Cleaned DataFrame
        """
        if df.empty:
            logger.warning("DataFrame is empty, returning as is")
            return df
            
        logger.info(f"Cleaning DataFrame with {len(df)} rows and {len(df.columns)} columns")
        
        # Make a copy to avoid modifying original
        cleaned_df = df.copy()
        
        # Remove completely empty rows
        original_rows = len(cleaned_df)
        cleaned_df = cleaned_df.dropna(how='all')
        removed_rows = original_rows - len(cleaned_df)
        if removed_rows > 0:
            logger.info(f"Removed {removed_rows} completely empty rows")
        
        # Remove completely empty columns
        original_cols = len(cleaned_df.columns)
        cleaned_df = cleaned_df.dropna(axis=1, how='all')
        removed_cols = original_cols - len(cleaned_df.columns)
        if removed_cols > 0:
            logger.info(f"Removed {removed_cols} completely empty columns")
        
        # Trim whitespace from string columns
        for col in cleaned_df.columns:
            if cleaned_df[col].dtype == 'object':
                cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
        
        # Replace empty strings and various null representations with NaN
        null_patterns = ['', ' ', 'nan', 'NaN', 'null', 'NULL', 'None', 'none', '-', '--', 'N/A', 'n/a']
        cleaned_df = cleaned_df.replace(null_patterns, np.nan)
        
        # Remove rows that are now empty after cleaning
        original_rows = len(cleaned_df)
        cleaned_df = cleaned_df.dropna(how='all')
        removed_rows = original_rows - len(cleaned_df)
        if removed_rows > 0:
            logger.info(f"Removed {removed_rows} additional empty rows after cleaning")
        
        logger.info(f"DataFrame cleaned: {len(cleaned_df)} rows, {len(cleaned_df.columns)} columns")
        return cleaned_df
    
    def normalize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize column names by removing special characters and standardizing format
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with normalized column names
        """
        if df.empty:
            return df
            
        logger.info("Normalizing column names")
        
        normalized_df = df.copy()
        new_columns = {}
        
        for col in df.columns:
            # Convert to string and strip whitespace
            col_str = str(col).strip()
            
            # Remove special characters and replace with underscore
            normalized_col = re.sub(r'[^\w\s]', '_', col_str)
            
            # Replace multiple spaces with single space
            normalized_col = re.sub(r'\s+', ' ', normalized_col)
            
            # Strip leading/trailing underscores and spaces
            normalized_col = normalized_col.strip('_ ').strip()
            
            # Replace spaces with underscores
            normalized_col = normalized_col.replace(' ', '_')
            
            # Convert to uppercase for consistency
            normalized_col = normalized_col.upper()
            
            new_columns[col] = normalized_col
        
        normalized_df = normalized_df.rename(columns=new_columns)
        
        logger.info(f"Normalized {len(new_columns)} column names")
        return normalized_df
    
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate rows from DataFrame
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with duplicates removed
        """
        if df.empty:
            return df
            
        original_rows = len(df)
        deduplicated_df = df.drop_duplicates()
        removed_rows = original_rows - len(deduplicated_df)
        
        if removed_rows > 0:
            logger.info(f"Removed {removed_rows} duplicate rows")
        else:
            logger.info("No duplicate rows found")
            
        return deduplicated_df
    
    def standardize_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardize data types for common columns
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with standardized data types
        """
        if df.empty:
            return df
            
        standardized_df = df.copy()
        
        # Common data type conversions
        for col in standardized_df.columns:
            col_lower = col.lower()
            
            # Try to convert numeric columns
            if any(keyword in col_lower for keyword in ['phone', 'id', 'zip', 'code']):
                try:
                    # Remove non-numeric characters for phone numbers
                    if 'phone' in col_lower:
                        standardized_df[col] = standardized_df[col].astype(str).str.replace(r'[^\d]', '', regex=True)
                    
                    standardized_df[col] = pd.to_numeric(standardized_df[col], errors='ignore')
                    logger.debug(f"Converted column '{col}' to numeric")
                except Exception as e:
                    logger.debug(f"Could not convert column '{col}' to numeric: {str(e)}")
            
            # Try to convert date columns
            elif any(keyword in col_lower for keyword in ['date', 'dob', 'birth']):
                try:
                    standardized_df[col] = pd.to_datetime(standardized_df[col], errors='coerce')
                    logger.debug(f"Converted column '{col}' to datetime")
                except Exception as e:
                    logger.debug(f"Could not convert column '{col}' to datetime: {str(e)}")
        
        return standardized_df
    
    def transform_single_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply all transformation steps to a single DataFrame
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: Fully transformed DataFrame
        """
        if df.empty:
            return df
            
        logger.info(f"Transforming DataFrame with {len(df)} rows")
        
        # Apply transformation steps
        transformed_df = self.clean_dataframe(df)
        transformed_df = self.normalize_column_names(transformed_df)
        transformed_df = self.remove_duplicates(transformed_df)
        transformed_df = self.standardize_data_types(transformed_df)
        
        logger.info(f"Transformation complete: {len(transformed_df)} rows, {len(transformed_df.columns)} columns")
        return transformed_df
    
    def transform_all_dataframes(self, dataframes: List[pd.DataFrame]) -> List[pd.DataFrame]:
        """
        Transform all DataFrames in the list
        
        Args:
            dataframes (List[pd.DataFrame]): List of DataFrames to transform
            
        Returns:
            List[pd.DataFrame]: List of transformed DataFrames
        """
        transformed_dataframes = []
        
        logger.info(f"Transforming {len(dataframes)} DataFrames")
        
        for i, df in enumerate(dataframes):
            try:
                if not df.empty:
                    transformed_df = self.transform_single_dataframe(df)
                    if not transformed_df.empty:
                        transformed_dataframes.append(transformed_df)
                        logger.info(f"Transformed DataFrame {i+1}: {len(transformed_df)} rows")
                    else:
                        logger.warning(f"DataFrame {i+1} became empty after transformation")
                else:
                    logger.warning(f"DataFrame {i+1} is empty, skipping")
                    
            except Exception as e:
                logger.error(f"Error transforming DataFrame {i+1}: {str(e)}")
                continue
        
        logger.info(f"Successfully transformed {len(transformed_dataframes)} DataFrames")
        return transformed_dataframes


if __name__ == "__main__":
    # Example usage
    transformer = DataTransformer()
    
    # Create a sample DataFrame
    sample_data = {
        'First Name': ['  John  ', '  Jane  ', '', '  John  '],
        'Last Name': ['Doe', 'Smith', None, 'Doe'],
        'Email': ['john@example.com', 'jane@example.com', '', 'john@example.com'],
        'Phone': ['123-456-7890', '(987) 654-3210', None, '123-456-7890']
    }
    
    df = pd.DataFrame(sample_data)
    print("Original DataFrame:")
    print(df)
    
    transformed_df = transformer.transform_single_dataframe(df)
    print("\nTransformed DataFrame:")
    print(transformed_df)
