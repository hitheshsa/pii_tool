"""
Helper Functions Module

Contains various utility functions used throughout the application.
"""

import os
import hashlib
import time
from datetime import datetime
from typing import Optional


def generate_filename(prefix: str, username: str, extension: str = "csv") -> str:
    """Generate a unique filename with timestamp"""
    timestamp = int(time.time())
    return f"{prefix}_{username}_{timestamp}.{extension}"


def ensure_directory_exists(directory_path: str):
    """Ensure a directory exists, create if it doesn't"""
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)


def get_file_size_mb(file_size_bytes: int) -> float:
    """Convert file size from bytes to MB"""
    return round(file_size_bytes / (1024 * 1024), 2)


def hash_file_content(content: bytes) -> str:
    """Generate SHA-256 hash of file content"""
    return hashlib.sha256(content).hexdigest()


def format_timestamp(timestamp_str: str) -> str:
    """Format timestamp string for display"""
    try:
        dt = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
        return dt.strftime('%Y-%m-%d %I:%M %p')
    except:
        return timestamp_str


def validate_file_extension(filename: str, allowed_extensions: list) -> bool:
    """Check if file has allowed extension"""
    if not filename:
        return False
    
    file_extension = filename.lower().split('.')[-1]
    return file_extension in [ext.lower() for ext in allowed_extensions]


def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing/replacing problematic characters"""
    # Remove or replace problematic characters
    problematic_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    for char in problematic_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Ensure filename is not empty
    if not filename:
        filename = f"file_{int(time.time())}"
    
    return filename


def get_device_browser_info() -> tuple[str, str]:
    """Get device and browser information (simplified fallback)"""
    try:
        # Try to use streamlit-user-agent if available
        from streamlit_user_agent import st_user_agent
        ua = st_user_agent()
        
        device_type = "Desktop"
        if getattr(ua, "is_mobile", False):
            device_type = "Mobile"
        elif getattr(ua, "is_tablet", False):
            device_type = "Tablet"
        
        browser = getattr(ua, "browser", None) or getattr(ua, "browser_family", None) or "Unknown"
        return device_type, str(browser)
    except:
        # Fallback to basic detection
        return "Desktop", "Unknown"


def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text to specified length with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def format_number(number: int) -> str:
    """Format number with thousands separator"""
    return f"{number:,}"


def calculate_percentage(part: int, total: int) -> float:
    """Calculate percentage with division by zero protection"""
    if total == 0:
        return 0.0
    return round((part / total) * 100, 2)
