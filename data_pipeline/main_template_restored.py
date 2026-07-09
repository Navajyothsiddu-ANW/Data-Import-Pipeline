"""
Clean template mapping method to restore functionality
"""
import logging

logger = logging.getLogger(__name__)

def apply_template_mapping(self, raw_data_file: str = "output/raw_extracted_data.csv", 
                          template_file: str = "template/import_template.csv") -> bool:
        """
        Apply dynamic template mapping to extracted data
        
        Args:
            raw_data_file (str): Path to raw extracted data CSV
            template_file (str): Path to user-provided template file
            
        Returns:
            bool: Success status
        """
        logger.info("Starting PHASE 2: Dynamic Template Mapping")
        
        try:
            # Initialize required modules if not already initialized
            if not hasattr(self, 'exporter'):
                from modules.exporter import DataExporter
                self.exporter = DataExporter(self.output_dir)
            if not hasattr(self, 'template_builder'):
                from modules.template_builder import TemplateBuilder
                self.template_builder = TemplateBuilder()
            
            # Validate inputs
            import os
            if not os.path.exists(raw_data_file):
                logger.error(f"Raw data file not found: {raw_data_file}")
                return False
            
            if not os.path.exists(template_file):
                logger.error(f"Template file not found: {template_file}")
                return False
            
            # Load raw data
            import pandas as pd
            raw_df = pd.read_csv(raw_data_file)
            logger.info(f"Loaded raw data: {len(raw_df)} rows, {len(raw_df.columns)} columns")
            
            # Apply dynamic template mapping
            logger.info("Applying dynamic template mapping...")
            final_df = self.template_builder.build_template_dataframe_dynamic(raw_data_file, template_file)
            logger.info(f"Dynamic mapping complete: {len(final_df)} rows, {len(final_df.columns)} columns")
            
            # Remove empty fields (keep only columns with actual data)
            logger.info(f"Checking for empty fields in {len(final_df.columns)} columns")
            final_df = self._remove_empty_fields(final_df)
            logger.info(f"After empty field removal: {len(final_df)} rows, {len(final_df.columns)} columns")
            logger.info(f"Final columns: {list(final_df.columns)}")
            
            # Export to Excel
            output_path = self.exporter.export_to_excel(final_df, "final_import_file.xlsx")
            logger.info(f"Template mapping completed: {output_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error in template mapping: {str(e)}")
            return False
