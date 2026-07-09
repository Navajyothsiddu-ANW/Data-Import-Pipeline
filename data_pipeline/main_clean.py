"""
Clean main.py section with direct export functionality
"""

def apply_template_mapping(self, raw_data_file: str = "output/raw_extracted_data.csv", 
                          template_file: str = "template/import_template.csv") -> bool:
        """
        Export all extracted data directly to Excel without template filtering
        
        Args:
            raw_data_file (str): Path to raw extracted data CSV
            template_file (str): Not used - template system disabled
            
        Returns:
            bool: Success status
        """
        try:
            logger.info("Starting direct data export (no template filtering)")
            logger.info(f"Raw data file: {raw_data_file}")
            
            # Initialize exporter if needed
            if not hasattr(self, 'exporter'):
                self.exporter = DataExporter(self.output_dir)
            
            # Load all extracted data as-is
            if not os.path.exists(raw_data_file):
                logger.error(f"Raw data file not found: {raw_data_file}")
                return False
            
            raw_df = pd.read_csv(raw_data_file)
            logger.info(f"Loaded raw data: {len(raw_df)} rows, {len(raw_df.columns)} columns")
            
            # Export all columns directly to Excel - no filtering
            output_path = self.exporter.export_to_excel(raw_df, "all_extracted_data.xlsx")
            logger.info(f"Direct export complete: {output_path}")
            logger.info(f"Exported all {len(raw_df.columns)} columns without template filtering")
            
            return True
            
        except Exception as e:
            logger.error(f"Error in direct export: {str(e)}")
            return False
