"""
Template Builder Module
Maps structured data to template columns and fills missing fields
"""

import pandas as pd
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TemplateBuilder:
    """Builds template-compliant DataFrames from structured data"""
    
    def __init__(self, config_path: str = "config/column_mapping.json"):
        """
        Initialize TemplateBuilder with configuration path only
        
        Args:
            config_path (str): Path to column mapping configuration
        """
        self.config_path = Path(config_path)
        self._load_column_mappings()
        logger.info("TemplateBuilder initialized - template will be read dynamically")
    
    def read_template_dynamically(self, template_path: str) -> List[str]:
        """
        Read template file dynamically and return column names
        
        Args:
            template_path (str): Path to user-provided template file
            
        Returns:
            List[str]: Template column names
        """
        try:
            template_path = Path(template_path)
            
            if not template_path.exists():
                raise FileNotFoundError(f"Template file not found: {template_path}")
            
            # Read template file (supports CSV and Excel)
            if template_path.suffix.lower() == '.csv':
                template_df = pd.read_csv(template_path)
            elif template_path.suffix.lower() in ['.xlsx', '.xls']:
                template_df = pd.read_excel(template_path)
            else:
                raise ValueError(f"Unsupported template format: {template_path.suffix}")
            
            template_columns = list(template_df.columns)
            logger.info(f"Dynamically read template with {len(template_columns)} columns: {template_columns}")
            
            return template_columns
            
        except Exception as e:
            logger.error(f"Error reading template dynamically: {str(e)}")
            raise
        def _load_column_mappings(self):
        """Load column mapping configuration"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    mappings = json.load(f)
                self.column_mappings = mappings.get('field_mappings', {})
                logger.info(f"Loaded {len(self.column_mappings)} column mappings")
            else:
                self.column_mappings = {}
                logger.info("No column mapping configuration found, using defaults")
        except Exception as e:
            logger.warning(f"Error loading column mappings: {str(e)}")
            self.column_mappings = {}
    
    def build_template_dataframe_dynamic(self, raw_data_path: str, template_path: str) -> pd.DataFrame:
        """
        Build template DataFrame dynamically based on user-provided template
        
        Args:
            raw_data_path (str): Path to raw extracted data CSV
            template_path (str): Path to user-provided template file
            
        Returns:
            pd.DataFrame: Template-compliant DataFrame
        """
        try:
            # Step 1: Read template dynamically
            template_columns = self.read_template_dynamically(template_path)
            
            # Step 2: Load raw data
            raw_df = pd.read_csv(raw_data_path)
            logger.info(f"Loaded raw data: {len(raw_df)} rows, {len(raw_df.columns)} columns")
            
            # Step 3: Filter data to template columns only
            available_template_columns = [col for col in template_columns if col in raw_df.columns]
            df = raw_df[available_template_columns].copy()
            logger.info(f"Filtered to {len(available_template_columns)} template columns: {available_template_columns}")
            
            # Step 4: Add missing template columns as empty
            missing_columns = [col for col in template_columns if col not in df.columns]
            for col in missing_columns:
                df[col] = ""
            logger.info(f"Added {len(missing_columns)} missing template columns: {missing_columns}")
            
            # Step 5: Reorder columns to match template exactly
            df = df[template_columns]
            logger.info(f"Reordered columns to match template structure")
            
            # Step 6: Apply smart filling for common patterns
            df = self._apply_smart_filling(df, template_columns)
            
            # Step 7: Remove unwanted fields (ensure no extra columns)
            df = df[template_columns]  # Double-check: only template columns
            
            logger.info(f"Dynamic template mapping complete: {len(df)} rows, {len(df.columns)} columns")
            logger.info(f"Final columns: {list(df.columns)}")
            
            return df
            
        except Exception as e:
            logger.error(f"Error building dynamic template DataFrame: {str(e)}")
            return pd.DataFrame()
    
    def _apply_smart_filling(self, df: pd.DataFrame, template_columns: List[str]) -> pd.DataFrame:
        """
        Apply smart filling for common field patterns
        
        Args:
            df (pd.DataFrame): DataFrame to fill
            template_columns (List[str]): Template column names
            
        Returns:
            pd.DataFrame: DataFrame with smart filling applied
        """
        try:
            logger.info("Applying smart filling for common patterns")
            
            # Split CUSTOMER_NAME → FIRSTNAME / LASTNAME
            if 'CUSTOMER_NAME' in df.columns and ('FIRSTNAME' in template_columns or 'LASTNAME' in template_columns):
                for idx, row in df.iterrows():
                    customer_name = str(row['CUSTOMER_NAME']).strip()
                    if customer_name and customer_name != '':
                        parts = customer_name.split()
                        if len(parts) >= 2:
                            if 'FIRSTNAME' in template_columns:
                                df.at[idx, 'FIRSTNAME'] = parts[0]
                            if 'LASTNAME' in template_columns:
                                df.at[idx, 'LASTNAME'] = ' '.join(parts[1:])
                        elif len(parts) == 1:
                            if 'FIRSTNAME' in template_columns:
                                df.at[idx, 'FIRSTNAME'] = parts[0]
                            if 'LASTNAME' in template_columns:
                                df.at[idx, 'LASTNAME'] = ''
                
                logger.info("Applied CUSTOMER_NAME → FIRSTNAME/LASTNAME splitting")
            
            # Generate CLIENT_CODE from company name
            if 'COMPANY' in df.columns and 'CLIENT_CODE' in template_columns:
                for idx, row in df.iterrows():
                    company = str(row['COMPANY']).strip()
                    if company and company != '':
                        # Generate simple client code: first 3 letters + random number
                        import random
                        code = company[:3].upper() + str(random.randint(100, 999))
                        df.at[idx, 'CLIENT_CODE'] = code
                
                logger.info("Generated CLIENT_CODE from COMPANY names")
            
            # Fill CLIENT_TYPE as "Business" if empty and in template
            if 'CLIENT_TYPE' in template_columns:
                for idx, row in df.iterrows():
                    if pd.isna(row['CLIENT_TYPE']) or str(row['CLIENT_TYPE']).strip() == '':
                        df.at[idx, 'CLIENT_TYPE'] = 'Business'
                
                logger.info("Filled empty CLIENT_TYPE with 'Business'")
            
            return df
            
        except Exception as e:
            logger.warning(f"Error in smart filling: {str(e)}")
            return df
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
        
        # Apply column mapping
        if column_mapping:
            mapped_df = mapped_df.rename(columns=column_mapping)
            logger.info(f"Mapped {len(column_mapping)} columns")
        
        return mapped_df
    
    def ensure_template_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Ensure all template columns exist in DataFrame
        
        Args:
            df (pd.DataFrame): Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with all template columns
        """
        if df.empty:
            # Create empty DataFrame with all template columns
            return pd.DataFrame(columns=self.template_columns)
        
        logger.info("Ensuring all template columns exist")
        
        # Create a copy to avoid modifying original
        ensured_df = df.copy()
        
        # Add missing template columns with empty values
        missing_columns = []
        for template_col in self.template_columns:
            if template_col not in ensured_df.columns:
                ensured_df[template_col] = ""
                missing_columns.append(template_col)
        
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
        for template_col in self.template_columns:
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
    
    def build_template_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Build template-compliant DataFrame from structured data
        
        Args:
            df (pd.DataFrame): Input DataFrame with structured data
            
        Returns:
            pd.DataFrame: Template-compliant DataFrame
        """
        if df.empty:
            return self.ensure_template_columns(df)
        
        logger.info(f"Building template DataFrame from {len(df)} rows")
        
        # Map columns to template names
        template_df = self.map_columns_to_template(df)
        
        # Ensure all template columns exist
        template_df = self.ensure_template_columns(template_df)
        
        # Reorder columns to match template
        template_df = self.reorder_columns_to_template(template_df)
        
        # IMPORTANT: Only keep template columns - remove all unwanted fields
        template_columns_only = [col for col in self.template_columns if col in template_df.columns]
        template_df = template_df[template_columns_only]
        
        # NEW: Remove empty fields (columns with no data)
        template_df = self._remove_empty_fields(template_df)
        
        logger.info(f"Template DataFrame built: {len(template_df)} rows, {len(template_df.columns)} columns")
        logger.info(f"Final columns: {list(template_df.columns)}")
        
        return template_df
    
    def _remove_empty_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove columns that are completely empty (no data)
        
        Args:
            df (pd.DataFrame): DataFrame to clean
            
        Returns:
            pd.DataFrame: DataFrame with empty columns removed
        """
        logger.info(f"Checking for empty fields in {len(df.columns)} columns")
        
        # Find columns that have at least one non-empty value
        non_empty_columns = []
        empty_columns = []
        
        for col in df.columns:
            # Check if column has any non-empty values
            non_empty_values = df[col].notna() & (df[col].astype(str).str.strip() != '')
            if non_empty_values.any():
                non_empty_columns.append(col)
            else:
                empty_columns.append(col)
        
        # Remove empty columns
        if empty_columns:
            df_cleaned = df[non_empty_columns].copy()
            logger.info(f"Removed {len(empty_columns)} empty columns: {empty_columns}")
            logger.info(f"Kept {len(non_empty_columns)} columns with data: {non_empty_columns}")
        else:
            df_cleaned = df.copy()
            logger.info("No empty columns found")
        
        return df_cleaned
    
    def build_all_template_dataframes(self, dataframes: List[pd.DataFrame]) -> List[pd.DataFrame]:
        """
        Convert all DataFrames to template-compliant format
        
        Args:
            dataframes (List[pd.DataFrame]): List of DataFrames to convert
            
        Returns:
            List[pd.DataFrame]: List of template-compliant DataFrames
        """
        template_dataframes = []
        
        logger.info(f"Building template DataFrames for {len(dataframes)} DataFrames")
        
        for i, df in enumerate(dataframes):
            try:
                template_df = self.build_template_dataframe(df)
                if not template_df.empty:
                    template_dataframes.append(template_df)
                    logger.info(f"Built template DataFrame {i+1}: {len(template_df)} rows")
                else:
                    logger.warning(f"DataFrame {i+1} is empty after template building")
                    
            except Exception as e:
                logger.error(f"Error building template DataFrame {i+1}: {str(e)}")
                continue
        
        logger.info(f"Successfully built {len(template_dataframes)} template DataFrames")
        return template_dataframes
    
    def get_template_info(self) -> Dict[str, Any]:
        """
        Get information about the template configuration
        
        Returns:
            Dict[str, Any]: Template information
        """
        return {
            'template_columns': self.template_columns,
            'column_mappings': self.column_mappings,
            'required_columns': self.required_columns,
            'total_columns': len(self.template_columns)
        }


if __name__ == "__main__":
    # Example usage
    builder = TemplateBuilder()
    
    # Test with sample data
    sample_data = {
        'First Name': ['John', 'Jane'],
        'Last Name': ['Doe', 'Smith'],
        'Email': ['john@example.com', 'jane@example.com'],
        'Account Number': ['ACC123', 'ACC456']
    }
    
    df = pd.DataFrame(sample_data)
    print("Original DataFrame:")
    print(df)
    
    template_df = builder.build_template_dataframe(df)
    print("\nTemplate DataFrame:")
    print(template_df)
    
    print("\nTemplate Info:")
    print(builder.get_template_info())
