# PII De-Identification Tool

A comprehensive tool for detecting and anonymizing Personally Identifiable Information (PII) in datasets.

## Features

- **PII Detection**: Automatically detects various types of PII including:
  - Aadhaar numbers
  - PAN cards
  - Credit card numbers
  - Email addresses
  - Phone numbers

- **De-identification Methods**:
  - Masking (partial hiding with XXXX)
  - Full anonymization (random replacement)
  - Pseudo-anonymization (consistent fake values)
  - Selective de-identification (field-specific rules)

- **User Management**: Secure authentication system with admin panel
- **Accuracy Analysis**: Comprehensive metrics and reporting
- **Export Options**: CSV data export and PDF reports

## Quick Start

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run main.py
```

### Access
- Open browser to: `http://localhost:8501`
- Create admin account
- Start processing PII data!

### Documentation
- **📋 Complete Setup Guide**: [docs/setup.md](docs/setup.md)
- **⚡ Quick Install**: [docs/installation.md](docs/installation.md)
- **📖 Usage Guide**: [docs/usage.md](docs/usage.md)
├── config/                # Configuration files
│   ├── __init__.py
│   ├── settings.py        # Application settings
│   └── patterns.py        # PII detection patterns
├── src/                   # Source code
│   ├── __init__.py
│   ├── auth/              # Authentication module
│   │   ├── __init__.py
│   │   ├── user_manager.py
│   │   ├── session_manager.py
│   │   └── validators.py
│   ├── pii/               # PII detection and processing
│   │   ├── __init__.py
│   │   ├── detector.py
│   │   ├── anonymizer.py
│   │   ├── validators.py
│   │   └── metrics.py
│   ├── utils/             # Utility functions
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── helpers.py
│   │   └── file_manager.py
│   ├── ui/                # User interface components
│   │   ├── __init__.py
│   │   ├── login_page.py
│   │   ├── main_app.py
│   │   ├── admin_panel.py
│   │   └── styles.py
│   └── reports/           # Report generation
│       ├── __init__.py
│       ├── pdf_generator.py
│       └── accuracy_report.py
├── tests/                 # Test files
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_pii.py
│   └── test_utils.py
├── data/                  # Data storage
│   ├── uploads/           # Uploaded files
│   ├── processed/         # Processed files
│   └── reports/           # Generated reports
└── docs/                  # Documentation
    ├── installation.md
    ├── usage.md
    └── api.md
```

## Installation

1. Clone the repository or download the files
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   streamlit run main.py
   ```

2. Open your web browser and navigate to the provided URL (usually `http://localhost:8501`)

3. Create an account or log in with existing credentials

4. Upload a CSV file containing data to analyze

5. Choose your preferred de-identification method

6. Download the processed data and reports

## Default Admin Credentials

- **Username**: admin
- **Password**: Generated automatically on first run (check console output)

## Security Features

- Password hashing with SHA-256
- Session management with token-based authentication
- User access logging
- Secure file handling

## Supported File Formats

- CSV files with UTF-8 encoding

## License

This project is licensed under the MIT License.

## Support

For support and questions, please refer to the documentation in the `docs/` folder.
