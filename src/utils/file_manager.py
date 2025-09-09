"""
File Management Module

Handles file operations including upload, storage, and retrieval.
"""

import os
import pandas as pd
import io
from typing import Optional, Tuple
from config.settings import UPLOAD_FOLDER, PROCESSED_FOLDER, REPORTS_FOLDER, MAX_FILE_SIZE_MB
from .helpers import ensure_directory_exists, generate_filename, sanitize_filename


class FileManager:
    """Main class for file management operations"""
    
    def __init__(self):
        self.upload_folder = UPLOAD_FOLDER
        self.processed_folder = PROCESSED_FOLDER
        self.reports_folder = REPORTS_FOLDER
        self.max_file_size_mb = MAX_FILE_SIZE_MB
        
        # Ensure directories exist
        ensure_directory_exists(self.upload_folder)
        ensure_directory_exists(self.processed_folder)
        ensure_directory_exists(self.reports_folder)
    
    def save_uploaded_file(self, uploaded_file, username: str) -> Optional[str]:
        """Save uploaded file to upload directory"""
        try:
            # Validate file size
            if uploaded_file.size > (self.max_file_size_mb * 1024 * 1024):
                return None
            
            # Generate safe filename
            safe_filename = sanitize_filename(uploaded_file.name)
            filename = generate_filename("Original_Data", username, 
                                       safe_filename.split('.')[-1])
            
            filepath = os.path.join(self.upload_folder, filename)
            
            # Save file
            with open(filepath, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            return filepath
        except Exception as e:
            print(f"Error saving uploaded file: {e}")
            return None
    
    def save_processed_file(self, dataframe: pd.DataFrame, username: str, 
                           prefix: str = "Deidentified_Data") -> Optional[str]:
        """Save processed dataframe to processed directory"""
        try:
            filename = generate_filename(prefix, username, "csv")
            filepath = os.path.join(self.processed_folder, filename)
            
            dataframe.to_csv(filepath, index=False, encoding="utf-8")
            return filepath
        except Exception as e:
            print(f"Error saving processed file: {e}")
            return None
    
    def save_report_file(self, report_content: bytes, username: str, 
                        prefix: str = "Report", extension: str = "pdf") -> Optional[str]:
        """Save report file to reports directory"""
        try:
            filename = generate_filename(prefix, username, extension)
            filepath = os.path.join(self.reports_folder, filename)
            
            with open(filepath, "wb") as f:
                f.write(report_content)
            
            return filepath
        except Exception as e:
            print(f"Error saving report file: {e}")
            return None
    
    def read_csv_file(self, filepath: str) -> Optional[pd.DataFrame]:
        """Read CSV file and return DataFrame"""
        try:
            return pd.read_csv(filepath, encoding="utf-8")
        except Exception as e:
            print(f"Error reading CSV file: {e}")
            return None
    
    def read_csv_from_bytes(self, file_bytes: bytes) -> Optional[pd.DataFrame]:
        """Read CSV from bytes and return DataFrame"""
        try:
            return pd.read_csv(io.BytesIO(file_bytes))
        except Exception as e:
            print(f"Error reading CSV from bytes: {e}")
            return None
    
    def delete_file(self, filepath: str) -> bool:
        """Delete a file safely"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
            return False
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    def get_file_info(self, filepath: str) -> Optional[dict]:
        """Get file information"""
        try:
            if not os.path.exists(filepath):
                return None
            
            stat = os.stat(filepath)
            return {
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'filename': os.path.basename(filepath)
            }
        except Exception as e:
            print(f"Error getting file info: {e}")
            return None
    
    def list_files_in_directory(self, directory: str) -> list:
        """List all files in a directory"""
        try:
            if not os.path.exists(directory):
                return []
            
            files = []
            for filename in os.listdir(directory):
                filepath = os.path.join(directory, filename)
                if os.path.isfile(filepath):
                    files.append({
                        'filename': filename,
                        'filepath': filepath,
                        'size': os.path.getsize(filepath)
                    })
            
            return files
        except Exception as e:
            print(f"Error listing files: {e}")
            return []
    
    def cleanup_old_files(self, directory: str, max_age_days: int = 30):
        """Clean up old files from directory"""
        try:
            import time
            current_time = time.time()
            max_age_seconds = max_age_days * 24 * 60 * 60
            
            for filename in os.listdir(directory):
                filepath = os.path.join(directory, filename)
                if os.path.isfile(filepath):
                    file_age = current_time - os.path.getmtime(filepath)
                    if file_age > max_age_seconds:
                        self.delete_file(filepath)
        except Exception as e:
            print(f"Error cleaning up old files: {e}")
