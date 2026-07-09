"""
Simple direct export script - no template filtering
"""

import pandas as pd
import os
from pathlib import Path
from modules.exporter import DataExporter
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def export_all_data_directly():
    """Export all extracted data directly to Excel without template filtering"""
    try:
        logger.info("Starting direct data export (no template filtering)")
        
        # Initialize exporter
        output_dir = Path("output")
        if not output_dir.exists():
            output_dir.mkdir(exist_ok=True)
        
        exporter = DataExporter(output_dir)
        
        # Load raw data
        raw_data_file = "output/raw_extracted_data.csv"
        if not os.path.exists(raw_data_file):
            logger.error(f"Raw data file not found: {raw_data_file}")
            return False
        
        raw_df = pd.read_csv(raw_data_file)
        logger.info(f"Loaded raw data: {len(raw_df)} rows, {len(raw_df.columns)} columns")
        logger.info(f"Columns: {list(raw_df.columns)}")
        
        # Export all columns directly to Excel - no filtering
        output_path = exporter.export_to_excel(raw_df, "all_extracted_data.xlsx")
        logger.info(f"Direct export complete: {output_path}")
        logger.info(f"Exported all {len(raw_df.columns)} columns without template filtering")
        
        return True
        
    except Exception as e:
        logger.error(f"Error in direct export: {str(e)}")
        return False

if __name__ == "__main__":
    export_all_data_directly()
