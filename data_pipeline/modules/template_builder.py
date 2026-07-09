"""
Dynamic Template Builder Module
Maps structured data to user-provided templates dynamically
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
    """Builds template-compliant DataFrames from structured data using dynamic templates"""
    
    def __init__(self, config_path: str = "config/column_mapping.json"):
        """
        Initialize TemplateBuilder with configuration path only
        
        Args:
            config_path (str): Path to column mapping configuration
        """
        self.config_path = Path(config_path)
        self._load_column_mappings()
        logger.info("TemplateBuilder initialized - template will be read dynamically")
    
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
            
            # Step 3: Filter data to template columns only (with fuzzy matching)
            available_template_columns = []
            for template_col in template_columns:
                # Direct match first
                if template_col in raw_df.columns:
                    available_template_columns.append(template_col)
                else:
                    # Try fuzzy matching for similar column names
                    for raw_col in raw_df.columns:
                        # Remove table_0_ prefix for comparison
                        clean_raw_col = raw_col.replace('table_0_', '').replace('table_1_', '').replace('table_2_', '')
                        if clean_raw_col == template_col:
                            # Rename the column to match template
                            raw_df = raw_df.rename(columns={raw_col: template_col})
                            available_template_columns.append(template_col)
                            logger.info(f"Renamed column '{raw_col}' to '{template_col}'")
                            break
                        # Try case-insensitive matching
                        elif clean_raw_col.lower() == template_col.lower():
                            raw_df = raw_df.rename(columns={raw_col: template_col})
                            available_template_columns.append(template_col)
                            logger.info(f"Renamed column '{raw_col}' to '{template_col}' (case-insensitive)")
                            break
            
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
