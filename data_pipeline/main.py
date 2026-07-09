"""
Working main.py with fixed template mapping
"""
import os
import pandas as pd
import logging
from pathlib import Path

# Import required modules
from modules.document_reader import DocumentReader
from modules.entity_detector import EntityDetector
from modules.ai_extractor import AIExtractor
from modules.field_detector import FieldDetector
from modules.data_parser import DataParser
from modules.exporter import DataExporter
from modules.template_builder import TemplateBuilder

logger = logging.getLogger(__name__)

class DocumentIntelligencePipeline:
    def __init__(self, config_path: str = "config/config.json", output_dir: str = "output"):
        self.config_path = config_path
        self.output_dir = output_dir
        self.document_reader = DocumentReader()
        self.entity_detector = EntityDetector()
        self.ai_extractor = AIExtractor()
        self.field_detector = FieldDetector()
        self.data_parser = DataParser()
        
    def run_pipeline(self, phase: str = "extract", raw_data: str = "output/raw_extracted_data.csv", 
                     template: str = "template/import_template.csv") -> dict:
        """Run the complete pipeline or specific phase"""
        try:
            if phase == "extract":
                return self._run_extraction_phase()
            elif phase == "map":
                return self._run_mapping_phase(raw_data, template)
            else:
                logger.error(f"Unknown phase: {phase}")
                return {"success": False, "error": f"Unknown phase: {phase}"}
                
        except Exception as e:
            logger.error(f"Pipeline error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _run_extraction_phase(self) -> dict:
        """Run extraction phase only"""
        try:
            logger.info("Starting PHASE 1: Data extraction only")
            
            # Initialize exporter
            if not hasattr(self, 'exporter'):
                self.exporter = DataExporter(self.output_dir)
            
            # Step 1: Discover documents
            raw_files_path = Path("raw_files")
            if not raw_files_path.exists():
                logger.error("raw_files directory not found")
                return {"success": False, "error": "raw_files directory not found"}
            
            file_paths = []
            for file_path in raw_files_path.glob("*"):
                if file_path.is_file() and file_path.suffix.lower() in ['.pdf', '.csv', '.xlsx', '.docx']:
                    file_paths.append(str(file_path))
            
            logger.info(f"Found {len(file_paths)} documents to process")
            
            # Step 2: Read documents
            all_document_data = []
            for file_path in file_paths:
                logger.info(f"Processing {file_path}")
                try:
                    document_data = self.document_reader.read_document(file_path)
                    all_document_data.append(document_data)
                    logger.info(f"Successfully extracted from {Path(file_path).name}: {len(document_data.get('tables', []))} tables, {len(document_data.get('text', ''))} chars text")
                except Exception as e:
                    logger.error(f"Failed to extract from {file_path}: {str(e)}")
                    all_document_data.append({"error": str(e), "file_type": "unknown"})
            
            # Step 3: Export raw data
            self._export_raw_data(all_document_data, file_paths)
            
            logger.info("PHASE 1 completed successfully")
            logger.info(f"Raw data exported to: {self.output_dir}/raw_extracted_data.csv")
            logger.info("Run with --phase map to apply template mapping")
            
            return {"success": True, "message": "Extraction completed successfully"}
            
        except Exception as e:
            logger.error(f"Extraction phase error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _run_mapping_phase(self, raw_data_file: str, template_file: str) -> dict:
        """Run template mapping phase"""
        try:
            logger.info("Starting PHASE 2: Dynamic Template Mapping")
            
            # Initialize modules
            if not hasattr(self, 'exporter'):
                self.exporter = DataExporter(self.output_dir)
            if not hasattr(self, 'template_builder'):
                self.template_builder = TemplateBuilder()
            
            # Use enhanced data if available, otherwise use original
            enhanced_data_file = raw_data_file.replace('.csv', '_enhanced.csv')
            if os.path.exists(enhanced_data_file):
                logger.info(f"Using enhanced data: {enhanced_data_file}")
                raw_data_file = enhanced_data_file
            else:
                logger.info(f"Using original data: {raw_data_file}")
            
            # Validate inputs
            if not os.path.exists(raw_data_file):
                logger.error(f"Raw data file not found: {raw_data_file}")
                return {"success": False, "error": f"Raw data file not found: {raw_data_file}"}
            
            if not os.path.exists(template_file):
                logger.error(f"Template file not found: {template_file}")
                return {"success": False, "error": f"Template file not found: {template_file}"}
            
            # Load raw data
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
            
            logger.info("PHASE 2 completed successfully")
            logger.info(f"Final output: {output_path}")
            
            return {"success": True, "message": "Template mapping completed successfully"}
            
        except Exception as e:
            logger.error(f"Template mapping error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _export_raw_data(self, all_document_data: list, file_paths: list):
        """Export raw extracted data for processing"""
        try:
            raw_export_data = []
            
            for doc_idx, document_data in enumerate(all_document_data):
                logger.info(f"Processing document {doc_idx + 1} for raw export")
                
                # Extract all fields from document data
                file_name = Path(file_paths[doc_idx]).name if doc_idx < len(file_paths) else "unknown"
                
                # Create record with all available data
                record = {
                    'file_name': file_name,
                    'file_type': document_data.get('file_type', 'unknown'),
                    'text_length': len(str(document_data.get('text', ''))),
                    'tables_count': len(document_data.get('tables', [])),
                    'has_text': bool(document_data.get('text', '')),
                    'has_tables': bool(document_data.get('tables', [])),
                    'error': str(document_data.get('error', ''))
                }
                
                # Add all extracted fields from document data
                for key, value in document_data.items():
                    if key not in ['file_type', 'text', 'tables', 'error']:
                        try:
                            # Convert all values to strings to avoid type issues
                            record[key] = str(value) if value is not None else ''
                        except Exception:
                            record[key] = ''
                
                # Also add any extracted text content
                if document_data.get('text'):
                    record['extracted_text'] = str(document_data.get('text', ''))
                
                # Add table data if available
                tables = document_data.get('tables', [])
                if tables:
                    for table_idx, table in enumerate(tables):
                        if hasattr(table, 'to_dict'):
                            table_dict = table.to_dict('records')
                            if table_dict:
                                # Flatten first row of table data
                                for col_name, value in table_dict[0].items():
                                    if col_name not in record:
                                        record[f'table_{table_idx}_{col_name}'] = str(value) if value is not None else ''
                
                raw_export_data.append(record)
            
            # Export to CSV with pandas
            df = pd.DataFrame(raw_export_data)
            output_path = Path(self.output_dir) / "raw_extracted_data.csv"
            
            df.to_csv(output_path, index=False, encoding='utf-8')
            logger.info(f"Raw extraction data exported to: {output_path}")
            logger.info(f"Exported {len(df)} records with {len(df.columns)} columns")
            
        except Exception as e:
            logger.error(f"Error exporting raw data: {str(e)}")
            # Don't fail the pipeline, just continue without raw export
    
    def _remove_empty_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove columns that are completely empty (no data)"""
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
        
        # Keep only non-empty columns
        df = df[non_empty_columns]
        logger.info(f"Removed {len(empty_columns)} empty columns: {empty_columns}")
        logger.info(f"Kept {len(non_empty_columns)} columns with data: {non_empty_columns}")
        
        return df

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Document Intelligence Pipeline")
    parser.add_argument("--phase", choices=["extract", "map"], default="extract", 
                       help="Pipeline phase to run")
    parser.add_argument("--raw_data", default="output/raw_extracted_data.csv",
                       help="Path to raw extracted data file")
    parser.add_argument("--template", default="template/import_template.csv",
                       help="Path to template file")
    
    args = parser.parse_args()
    
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    pipeline = DocumentIntelligencePipeline()
    result = pipeline.run_pipeline(phase=args.phase, raw_data=args.raw_data, template=args.template)
    
    if result["success"]:
        print("✅ Pipeline completed successfully")
        if "message" in result:
            print(f"📋 {result['message']}")
    else:
        print(f"❌ Pipeline failed: {result.get('error', 'Unknown error')}")
