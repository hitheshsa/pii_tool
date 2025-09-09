# Complete Installation and Setup Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Initial Setup](#initial-setup)
4. [Configuration](#configuration)
5. [First Run](#first-run)
6. [Database Setup](#database-setup)
7. [Testing Installation](#testing-installation)
8. [Troubleshooting](#troubleshooting)
9. [Production Deployment](#production-deployment)

## Prerequisites

### System Requirements
- **Operating System**: Windows 10+, macOS 10.14+, or Linux
- **Python**: Version 3.8 or higher
- **Memory**: Minimum 4GB RAM (8GB recommended for large files)
- **Storage**: At least 1GB free space
- **Browser**: Chrome, Firefox, Safari, or Edge (latest versions)

### Required Software
1. **Python 3.8+**
   - Download from [python.org](https://www.python.org/downloads/)
   - Ensure pip is included during installation
   - Add Python to system PATH

2. **Git** (optional, for cloning)
   - Download from [git-scm.com](https://git-scm.com/)

### Verify Prerequisites
```bash
# Check Python version
python --version

# Check pip version
pip --version
```

## Installation

### Option 1: Download ZIP
1. Download the project ZIP file
2. Extract to your desired location
3. Navigate to the extracted folder

### Option 2: Git Clone
```bash
git clone <repository-url>
cd pii_tool
```

### Install Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# For development (optional)
pip install -r requirements-dev.txt
```

## Initial Setup

### 1. Project Structure Verification
Ensure your project structure looks like this:
```
pii_tool/
├── main.py                 # Application entry point
├── requirements.txt        # Dependencies
├── config/                 # Configuration files
├── src/                    # Source code
├── tests/                  # Test files
├── docs/                   # Documentation
└── data/                   # Data storage (auto-created)
```

### 2. Create Data Directories
The application will auto-create these, but you can create them manually:
```bash
# Windows
mkdir data\uploads data\processed data\reports

# macOS/Linux
mkdir -p data/{uploads,processed,reports}
```

### 3. Environment Variables (Optional)
Create a `.env` file in the project root for custom settings:
```env
# Database configuration
DATABASE_PATH=data/pii_tool.db

# Application settings
PAGE_TITLE=PII De-Identification Tool
UPLOAD_MAX_SIZE_MB=200

# Security settings
SESSION_TIMEOUT_MINUTES=30
MAX_LOGIN_ATTEMPTS=5
```

## Configuration

### 1. Basic Configuration
Edit `config/settings.py` for basic settings:
```python
# Application Configuration
PAGE_TITLE = "PII De-Identification Tool"
DATABASE_PATH = "data/pii_tool.db"
UPLOAD_FOLDER = "data/uploads"
PROCESSED_FOLDER = "data/processed"
REPORTS_FOLDER = "data/reports"

# File Upload Settings
MAX_UPLOAD_SIZE = 200 * 1024 * 1024  # 200MB
ALLOWED_EXTENSIONS = {'.csv', '.xlsx', '.xls'}

# Security Settings
SESSION_TIMEOUT = 1800  # 30 minutes
MAX_LOGIN_ATTEMPTS = 5
PASSWORD_MIN_LENGTH = 8
```

### 2. PII Detection Patterns
Customize PII detection in `config/patterns.py`:
- Add new regex patterns
- Modify existing detection rules
- Configure validation algorithms

### 3. Streamlit Configuration (Optional)
Create `.streamlit/config.toml` for Streamlit-specific settings:
```toml
[server]
port = 8501
address = "localhost"
maxUploadSize = 200

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
```

## First Run

### 1. Start the Application
```bash
# Navigate to project directory
cd pii_tool

# Start the application
streamlit run main.py
```

### 2. Access the Application
- Open your browser
- Navigate to: `http://localhost:8501`
- You should see the login page

### 3. Create First Admin User
1. Click "Don't have an account? Sign up here"
2. Fill in the registration form:
   - **Username**: Choose an admin username
   - **Email**: Your email address
   - **Password**: Strong password (8+ characters)
   - **Role**: Select "Admin" for first user
3. Click "Create Account"

### 4. Login and Verify
1. Login with your new credentials
2. You should see the main application interface
3. Navigate to the Admin Panel to verify admin access

## Database Setup

### Automatic Database Creation
The application automatically creates the SQLite database on first run with these tables:
- `users` - User accounts and authentication
- `user_sessions` - Session management
- `upload_history` - File upload tracking
- `processing_logs` - Processing activity logs

### Manual Database Initialization (if needed)
```python
# Run this Python script if database issues occur
from src.utils.database import init_db
init_db()
print("Database initialized successfully!")
```

### Database Location
- Default: `data/pii_tool.db`
- Customizable in `config/settings.py`
- Backup recommended for production use

## Testing Installation

### 1. Run Unit Tests
```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/test_auth.py -v    # Authentication tests
python -m pytest tests/test_pii.py -v     # PII processing tests
```

### 2. Test Core Functionality
1. **Login System**: Create and login with test account
2. **File Upload**: Upload a sample CSV file
3. **PII Detection**: Verify PII patterns are detected
4. **Anonymization**: Test data anonymization features
5. **Report Generation**: Generate and download a PDF report

### 3. Sample Test Data
Create a test CSV file with PII data:
```csv
name,email,phone,ssn,credit_card
John Doe,john@example.com,555-123-4567,123-45-6789,4532-1234-5678-9012
Jane Smith,jane@test.com,555-987-6543,987-65-4321,5555-4444-3333-2222
```

## Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Error: Module not found
# Solution: Verify Python path and reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### 2. Database Errors
```bash
# Error: Database locked or corrupted
# Solution: Delete and recreate database
rm data/pii_tool.db
# Restart application to auto-recreate
```

#### 3. Port Already in Use
```bash
# Error: Port 8501 is already in use
# Solution: Use different port
streamlit run main.py --server.port 8502
```

#### 4. File Upload Issues
- Check file size limits in settings
- Verify upload directory permissions
- Ensure supported file formats (.csv, .xlsx, .xls)

#### 5. Memory Issues with Large Files
- Increase system memory allocation
- Process files in smaller chunks
- Use file streaming for very large datasets

### Debug Mode
Enable debug mode for troubleshooting:
```python
# In config/settings.py
DEBUG = True
VERBOSE_LOGGING = True
```

### Log Files
Check application logs for detailed error information:
- Streamlit logs: Usually displayed in terminal
- Application logs: Check `data/logs/` directory (if configured)

## Production Deployment

### 1. Security Hardening
```python
# config/settings.py - Production settings
DEBUG = False
SECURE_COOKIES = True
HTTPS_ONLY = True
SESSION_TIMEOUT = 900  # 15 minutes
```

### 2. Environment Variables
Set production environment variables:
```bash
export STREAMLIT_SERVER_PORT=8501
export STREAMLIT_SERVER_ADDRESS=0.0.0.0
export DATABASE_PATH=/app/data/production.db
```

### 3. Database Backup
```bash
# Regular database backups
cp data/pii_tool.db data/backups/pii_tool_$(date +%Y%m%d).db
```

### 4. Reverse Proxy (Optional)
For production deployment behind nginx or Apache:
```nginx
# nginx configuration example
location / {
    proxy_pass http://localhost:8501;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### 5. SSL Certificate
For HTTPS deployment:
- Obtain SSL certificate
- Configure reverse proxy with SSL
- Update application settings for secure cookies

## Performance Optimization

### 1. File Processing
- Enable chunked processing for large files
- Configure memory limits appropriately
- Use database indexing for faster queries

### 2. Caching
- Enable Streamlit caching for repeated operations
- Cache PII detection patterns
- Use session state efficiently

### 3. Resource Monitoring
- Monitor memory usage during file processing
- Set appropriate upload size limits
- Configure automatic cleanup of temporary files

## Support and Maintenance

### Regular Maintenance Tasks
1. **Database Backup**: Weekly automated backups
2. **Log Rotation**: Clean old log files monthly
3. **Dependency Updates**: Check for security updates quarterly
4. **Performance Monitoring**: Monitor memory and processing times

### Getting Help
- Check the troubleshooting section above
- Review application logs for error details
- Test with smaller datasets to isolate issues
- Verify all dependencies are correctly installed

### Updates and Upgrades
- Always backup database before updates
- Test updates in development environment first
- Follow semantic versioning for compatibility

---

## Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] Project downloaded/cloned
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Application started (`streamlit run main.py`)
- [ ] Browser opened to `http://localhost:8501`
- [ ] First admin user created
- [ ] Sample file uploaded and processed
- [ ] Tests passed (`python -m pytest tests/ -v`)

**🎉 Your PII De-Identification Tool is now ready for use!**
