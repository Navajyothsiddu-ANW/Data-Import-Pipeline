"""
File Detector Module
Scans folder and detects file types for processing
"""

import os
import logging
from pathlib import Path
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FileDetector:
    """Detects and categorizes files in the raw files directory"""
    
    # Supported file extensions
    SUPPORTED_EXTENSIONS = {
        '.csv': 'csv',
        '.xlsx': 'excel',
        '.xls': 'excel',
        '.pdf': 'pdf',
        '.docx': 'docx'
    }
    
    def __init__(self, raw_folder: str):
        """
        Initialize FileDetector with raw folder path
        
        Args:
            raw_folder (str): Path to the raw files directory
        """
        self.raw_folder = Path(raw_folder)
        
    def scan_folder(self) -> Dict[str, List[str]]:
        """
        Scan the raw folder and categorize files by type
        
        Returns:
            Dict[str, List[str]]: Dictionary with file types as keys and file paths as values
        """
        if not self.raw_folder.exists():
            logger.error(f"Raw folder does not exist: {self.raw_folder}")
            return {}
            
        categorized_files = {
            'csv': [],
            'excel': [],
            'pdf': [],
            'docx': [],
            'unsupported': []
        }
        
        logger.info(f"Scanning folder: {self.raw_folder}")
        
        # Iterate through all files in the directory
        for file_path in self.raw_folder.iterdir():
            if file_path.is_file():
                file_extension = file_path.suffix.lower()
                
                if file_extension in self.SUPPORTED_EXTENSIONS:
                    file_type = self.SUPPORTED_EXTENSIONS[file_extension]
                    categorized_files[file_type].append(str(file_path))
                    logger.info(f"Found {file_type} file: {file_path.name}")
                else:
                    categorized_files['unsupported'].append(str(file_path))
                    logger.warning(f"Unsupported file type: {file_path.name} ({file_extension})")
        
        # Log summary
        total_files = sum(len(files) for files in categorized_files.values() if files)
        logger.info(f"Found {total_files} files total")
        for file_type, files in categorized_files.items():
            if files and file_type != 'unsupported':
                logger.info(f"  {file_type}: {len(files)} files")
                
        if categorized_files['unsupported']:
            logger.warning(f"Unsupported files: {len(categorized_files['unsupported'])}")
            
        return categorized_files
    
    def get_supported_files(self) -> Dict[str, List[str]]:
        """
        Get only supported files (excluding unsupported)
        
        Returns:
            Dict[str, List[str]]: Dictionary with only supported file types
        """
        all_files = self.scan_folder()
        supported_files = {k: v for k, v in all_files.items() if k != 'unsupported'}
        return supported_files
    
    def validate_folder(self) -> bool:
        """
        Validate that the raw folder exists and is accessible
        
        Returns:
            bool: True if folder is valid, False otherwise
        """
        if not self.raw_folder.exists():
            logger.error(f"Raw folder does not exist: {self.raw_folder}")
            return False
            
        if not self.raw_folder.is_dir():
            logger.error(f"Path is not a directory: {self.raw_folder}")
            return False
            
        return True


if __name__ == "__main__":
    # Example usage
    detector = FileDetector("raw_files")
    if detector.validate_folder():
        files = detector.scan_folder()
        print("Detected files:", files)
