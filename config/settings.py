"""
Application Settings and Configuration

This module contains all the configuration settings for the PII tool.
"""

import os
from datetime import timezone, timedelta

# Database settings
DATABASE_NAME = "users.db"
DATABASE_PATH = os.path.join(os.getcwd(), DATABASE_NAME)

# Session settings
SESSION_TIMEOUT_HOURS = 24
DEFAULT_ADMIN_USERNAME = "admin"

# Time zone settings
IST_TIMEZONE = timezone(timedelta(hours=5, minutes=30))

# File settings
UPLOAD_FOLDER = "data/uploads"
PROCESSED_FOLDER = "data/processed" 
REPORTS_FOLDER = "data/reports"
MAX_FILE_SIZE_MB = 50

# UI settings
PAGE_TITLE = "PII De-Identification Tool"
PAGE_ICON = "🔒"
LAYOUT = "wide"

# Security settings
PASSWORD_MIN_LENGTH = 8
REQUIRE_UPPERCASE = True
REQUIRE_LOWERCASE = True
REQUIRE_SPECIAL_CHAR = True
SPECIAL_CHARACTERS = "!@#$%^&*()_+-=[]{}|;:,.<>?"

# PII Detection settings
CHUNK_SIZE = 1000  # Process data in chunks for large files
MAX_ROWS_DISPLAY = 100  # Maximum rows to display in preview

# Report settings
REPORT_AUTHOR = "PII De-Identification Tool"
REPORT_VERSION = "2.0.0"
