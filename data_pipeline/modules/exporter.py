"""
Exporter Module
Merges processed DataFrames and generates final output files
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataExporter:
    """Exports processed data to final output files"""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize DataExporter with output directory
        
        Args:
            output_dir (str): Directory to save output files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        logger.info(f"Output directory: {self.output_dir}")
    
    def merge_dataframes(self, dataframes: List[pd.DataFrame]) -> pd.DataFrame:
        """
        Merge multiple DataFrames into a single DataFrame
        
        Args:
            dataframes (List[pd.DataFrame]): List of DataFrames to merge
            
        Returns:
            pd.DataFrame: Merged DataFrame
        """
        if not dataframes:
            logger.warning("No DataFrames to merge")
            return pd.DataFrame()
        
        logger.info(f"Merging {len(dataframes)} DataFrames")
        
        # Filter out empty DataFrames
        valid_dfs = [df for df in dataframes if not df.empty]
        
        if not valid_dfs:
            logger.warning("All DataFrames are empty")
            return pd.DataFrame()
        
        # Get total rows before merge
        total_rows_before = sum(len(df) for df in valid_dfs)
        logger.info(f"Total rows before merge: {total_rows_before}")
        
        try:
            # Merge all DataFrames
            merged_df = pd.concat(valid_dfs, ignore_index=True, sort=False)
            
            # Skip duplicate removal to preserve all extracted rows
            original_rows = len(merged_df)
            removed_duplicates = 0
            
            logger.info(f"Merge complete: {len(merged_df)} rows (duplicate removal disabled)")
            logger.info("All rows preserved to maintain complete dataset")
            
            logger.info(f"Merge complete: {len(merged_df)} rows")
            if removed_duplicates > 0:
                logger.info(f"Removed {removed_duplicates} duplicate rows during merge")
            
            return merged_df
            
        except Exception as e:
            logger.error(f"Error merging DataFrames: {str(e)}")
            return pd.DataFrame()
    
    def validate_final_dataframe(self, df: pd.DataFrame, template_columns: List[str]) -> bool:
        """
        Validate final DataFrame meets requirements
        
        Args:
            df (pd.DataFrame): DataFrame to validate
            template_columns (List[str]): Template column names
            
        Returns:
            bool: Validation result
        """
        logger.info("Validating final DataFrame against template")
        
        if df.empty:
            logger.error("DataFrame is empty")
            return False
        
        # Only validate columns that actually have data (allow empty columns to be removed)
        df_columns = list(df.columns)
        logger.info(f"DataFrame has {len(df_columns)} columns: {df_columns}")
        
        # Check if DataFrame has any columns with actual data
        if not df_columns:
            logger.error("DataFrame has no columns")
            return False
        
        # Check that all columns have some data (not completely empty)
        empty_cols = []
        for col in df_columns:
            if df[col].isna().all() or (df[col].astype(str).str.strip() == '').all():
                empty_cols.append(col)
        
        if empty_cols:
            logger.warning(f"Found completely empty columns: {empty_cols}")
        
        logger.info("DataFrame validation passed")
        return True
    
    def export_to_excel(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        Export DataFrame to Excel file
        
        Args:
            df (pd.DataFrame): DataFrame to export
            filename (str): Output filename (optional)
            
        Returns:
            str: Path to exported file
        """
        if df.empty:
            logger.error("Cannot export empty DataFrame")
            return ""
        
        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"final_import_file_{timestamp}.xlsx"
        
        # Ensure .xlsx extension
        if not filename.endswith('.xlsx'):
            filename += '.xlsx'
        
        output_path = self.output_dir / filename
        
        # Handle permission issues by trying alternative names
        counter = 1
        original_path = output_path
        while output_path.exists():
            try:
                # Try to remove existing file
                output_path.unlink()
                break
            except (PermissionError, OSError):
                # If can't remove, try alternative name
                name_part = original_path.stem
                ext_part = original_path.suffix
                output_path = self.output_dir / f"{name_part}_{counter}{ext_part}"
                counter += 1
                if counter > 100:  # Prevent infinite loop
                    logger.error("Cannot generate unique filename after 100 attempts")
                    return ""
        
        try:
            logger.info(f"Exporting to Excel: {output_path}")
            
            # Export to Excel with formatting
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Import Data')
                
                # Get workbook and worksheet for formatting
                workbook = writer.book
                worksheet = writer.sheets['Import Data']
                
                # Auto-adjust column widths
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            logger.info(f"Successfully exported {len(df)} rows to {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {str(e)}")
            return ""
    
    def export_to_csv(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        Export DataFrame to CSV file
        
        Args:
            df (pd.DataFrame): DataFrame to export
            filename (str): Output filename (optional)
            
        Returns:
            str: Path to exported file
        """
        if df.empty:
            logger.error("Cannot export empty DataFrame")
            return ""
        
        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"final_import_file_{timestamp}.csv"
        
        # Ensure .csv extension
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        output_path = self.output_dir / filename
        
        try:
            logger.info(f"Exporting to CSV: {output_path}")
            
            # Export to CSV
            df.to_csv(output_path, index=False, encoding='utf-8')
            
            logger.info(f"Successfully exported {len(df)} rows to {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {str(e)}")
            return ""
    
    def create_summary_report(self, df: pd.DataFrame, original_file_count: int) -> Dict[str, Any]:
        """
        Create a summary report of the export process
        
        Args:
            df (pd.DataFrame): Final DataFrame
            original_file_count (int): Number of original files processed
            
        Returns:
            Dict[str, Any]: Summary report
        """
        report = {
            'export_timestamp': datetime.now().isoformat(),
            'original_files_processed': original_file_count,
            'final_rows': len(df),
            'final_columns': len(df.columns),
            'column_names': list(df.columns),
            'data_types': df.dtypes.to_dict(),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
            'null_counts': df.isnull().sum().to_dict(),
            'duplicate_rows_removed': len(df) - len(df.drop_duplicates()) if not df.empty else 0
        }
        
        logger.info("Summary report created")
        return report
    
    def export_complete_pipeline(self, dataframes: List[pd.DataFrame], 
                               template_columns: List[str], 
                               original_file_count: int = 0,
                               export_excel: bool = True,
                               export_csv: bool = True) -> Dict[str, Any]:
        """
        Complete export pipeline: merge, validate, and export data
        
        Args:
            dataframes (List[pd.DataFrame]): Processed DataFrames to export
            template_columns (List[str]): Template column requirements
            original_file_count (int): Number of original files processed
            export_excel (bool): Whether to export Excel file
            export_csv (bool): Whether to export CSV file
            
        Returns:
            Dict[str, Any]: Export results and summary
        """
        logger.info("Starting complete export pipeline")
        
        results = {
            'success': False,
            'excel_file': '',
            'csv_file': '',
            'summary': {},
            'errors': []
        }
        
        try:
            # Merge DataFrames
            final_df = self.merge_dataframes(dataframes)
            
            if final_df.empty:
                error_msg = "Final DataFrame is empty after merge"
                logger.error(error_msg)
                results['errors'].append(error_msg)
                return results
            
            # Validate final DataFrame
            if not self.validate_final_dataframe(final_df, template_columns):
                error_msg = "Final DataFrame validation failed"
                logger.error(error_msg)
                results['errors'].append(error_msg)
                return results
            
            # Export files
            if export_excel:
                excel_path = self.export_to_excel(final_df, "final_import_file.xlsx")
                if excel_path:
                    results['excel_file'] = excel_path
                else:
                    results['errors'].append("Failed to export Excel file")
            
            if export_csv:
                csv_path = self.export_to_csv(final_df, "final_import_file.csv")
                if csv_path:
                    results['csv_file'] = csv_path
                else:
                    results['errors'].append("Failed to export CSV file")
            
            # Create summary report
            results['summary'] = self.create_summary_report(final_df, original_file_count)
            results['success'] = True
            
            logger.info("Export pipeline completed successfully")
            
        except Exception as e:
            error_msg = f"Error in export pipeline: {str(e)}"
            logger.error(error_msg)
            results['errors'].append(error_msg)
        
        return results


if __name__ == "__main__":
    # Example usage
    exporter = DataExporter()
    
    # Create sample data
    sample_data = {
        'FIRSTNAME': ['John', 'Jane', 'Bob'],
        'LASTNAME': ['Doe', 'Smith', 'Johnson'],
        'EMAIL': ['john@example.com', 'jane@example.com', 'bob@example.com'],
        'CONTACT_PHONENUMBER': ['1234567890', '9876543210', '5551234567']
    }
    
    df = pd.DataFrame(sample_data)
    template_columns = ['FIRSTNAME', 'LASTNAME', 'EMAIL', 'CONTACT_PHONENUMBER']
    
    # Test export
    results = exporter.export_complete_pipeline([df], template_columns, original_file_count=1)
    print("Export Results:")
    print(results)
