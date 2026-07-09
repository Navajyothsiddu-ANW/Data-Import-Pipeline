"""
Restore template mapping functionality
"""
import pandas as pd
import os
from pathlib import Path
from modules.exporter import DataExporter
from modules.template_builder import TemplateBuilder
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def restore_template_mapping():
    """Test restored template mapping functionality"""
    try:
        logger.info("Starting PHASE 2: Dynamic Template Mapping (RESTORED)")
        
        # Initialize modules
        output_dir = Path("output")
        if not output_dir.exists():
            output_dir.mkdir(exist_ok=True)
        
        exporter = DataExporter(output_dir)
        template_builder = TemplateBuilder()
        
        # Validate inputs
        raw_data_file = "output/raw_extracted_data.csv"
        template_file = "template/import_template.csv"
        
        if not os.path.exists(raw_data_file):
            logger.error(f"Raw data file not found: {raw_data_file}")
            return False
        
        if not os.path.exists(template_file):
            logger.error(f"Template file not found: {template_file}")
            return False
        
        # Load raw data
        raw_df = pd.read_csv(raw_data_file)
        logger.info(f"Loaded raw data: {len(raw_df)} rows, {len(raw_df.columns)} columns")
        
        # Apply dynamic template mapping
        logger.info("Applying dynamic template mapping...")
        final_df = template_builder.build_template_dataframe_dynamic(raw_data_file, template_file)
        logger.info(f"Dynamic mapping complete: {len(final_df)} rows, {len(final_df.columns)} columns")
        
        # Remove empty fields (keep only columns with actual data)
        logger.info(f"Checking for empty fields in {len(final_df.columns)} columns")
        
        # Find columns that have at least one non-empty value
        non_empty_columns = []
        empty_columns = []
        
        for col in final_df.columns:
            # Check if column has any non-empty values
            non_empty_values = final_df[col].notna() & (final_df[col].astype(str).str.strip() != '')
            if non_empty_values.any():
                non_empty_columns.append(col)
            else:
                empty_columns.append(col)
        
        # Keep only non-empty columns
        final_df = final_df[non_empty_columns]
        logger.info(f"Removed {len(empty_columns)} empty columns: {empty_columns}")
        logger.info(f"Kept {len(non_empty_columns)} columns with data: {non_empty_columns}")
        logger.info(f"After empty field removal: {len(final_df)} rows, {len(final_df.columns)} columns")
        logger.info(f"Final columns: {list(final_df.columns)}")
        
        # Export to Excel
        output_path = exporter.export_to_excel(final_df, "final_import_file.xlsx")
        logger.info(f"Template mapping completed: {output_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error in template mapping: {str(e)}")
        return False

if __name__ == "__main__":
    restore_template_mapping()
