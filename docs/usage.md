# Usage Guide

## Getting Started

### 1. Login

1. Open the application in your web browser
2. Use the **Login** tab to sign in with existing credentials
3. Or use the **Sign Up** tab to create a new account

**Default Admin Credentials:**
- Username: `admin`
- Password: Generated on first run (check console output)

### 2. Upload Data

1. Once logged in, you'll see the main interface
2. Click **"Choose a CSV file to analyze"**
3. Select a CSV file containing data you want to scan for PII
4. The file will be uploaded and processed automatically

### 3. Review Data Preview

- **Original Data**: View your uploaded data
- **Masked Preview**: See a quick masked version using regex patterns
- Download the quick masked version if needed

### 4. Choose De-identification Method

Select from four available methods:

**Masking**: Partially hides PII with X's
- Example: `john.doe@example.com` → `j****e@example.com`

**Anonymization**: Replaces PII with random values
- Example: `john.doe@example.com` → `abc123@def456.com`

**Pseudo-Anonymization**: Replaces PII with consistent fake values
- Example: `john.doe@example.com` → `user1@example.com`

**Selective**: Uses field-specific rules
- Credit cards: Show only last 4 digits
- Emails: Replace with numbered users but keep domain

### 5. View Results

After processing:
- **De-identified Data**: View the processed dataset
- **Performance Metrics**: See detection accuracy statistics
- **PII Summary**: View detected PII by column

### 6. Download Results

**CSV Download**: Get the de-identified data as a CSV file
**Report Download**: Get a comprehensive PDF accuracy report

## Understanding Metrics

### Detection Metrics

**True Positives (TP)**: Correctly identified PII instances
**True Negatives (TN)**: Correctly identified non-PII data
**False Positives (FP)**: Incorrectly flagged non-PII as PII
**False Negatives (FN)**: Missed actual PII instances

### Performance Scores

**Accuracy**: Overall correctness percentage
**Precision**: Percentage of positive predictions that were correct
**Recall**: Percentage of actual PII that was detected
**F1-Score**: Balanced measure of precision and recall

## Admin Panel (Admin Users Only)

Administrators have access to additional features:

### User Management
- View all registered users
- Delete user accounts
- Monitor user activity

### Data Management
- View all uploaded files
- Download original data
- Delete processed files
- Clear bulk data

### Access Logs
- Monitor user login/logout activities
- Track file uploads
- Clear access logs

## Supported PII Types

The tool detects the following types of PII:

**Aadhaar Numbers**: 12-digit Indian identification numbers
- Format: XXXX-XXXX-XXXX or XXXXXXXXXXXX
- Validation: Verhoeff checksum algorithm

**PAN Cards**: 10-character Indian tax identification
- Format: ABCDE1234F
- Validation: Entity type and check digit verification

**Credit Cards**: 13-19 digit payment card numbers
- Validation: Luhn algorithm
- Supports major card networks

**Email Addresses**: RFC 5322 compliant email addresses
- Validation: Format, domain, and character validation

**Phone Numbers**: 10-digit Indian mobile numbers
- Format: Starting with 6, 7, 8, or 9
- Example: 9876543210

## Best Practices

### Data Preparation
1. **Clean Data**: Remove unnecessary formatting before upload
2. **File Size**: Keep files under 50MB for optimal performance
3. **Encoding**: Use UTF-8 encoding for CSV files

### Method Selection
1. **Masking**: For data that needs to retain some original characteristics
2. **Anonymization**: For complete privacy protection
3. **Pseudo-Anonymization**: For consistent replacement across datasets
4. **Selective**: For balanced protection and utility

### Security Considerations
1. **Regular Cleanup**: Regularly delete old processed files
2. **Access Control**: Use strong passwords and limit admin access
3. **Data Handling**: Ensure secure disposal of sensitive data

## Troubleshooting

### Upload Issues
- **File Too Large**: Reduce file size or split into smaller files
- **Format Error**: Ensure file is in CSV format with proper encoding
- **Permission Error**: Check file permissions and disk space

### Processing Issues
- **No PII Detected**: Verify data contains expected PII types
- **High False Positives**: Consider adjusting detection sensitivity
- **Low Accuracy**: Review data quality and PII patterns

### Performance Issues
- **Slow Processing**: Reduce file size or increase system resources
- **Memory Errors**: Process smaller chunks of data
- **Timeout**: Increase timeout settings in configuration

## Advanced Features

### Batch Processing
For multiple files:
1. Process files individually
2. Download results separately
3. Combine results as needed

### Custom Patterns
Administrators can modify detection patterns in:
`config/patterns.py`

### Report Customization
Modify report templates in:
`src/reports/pdf_generator.py`

## API Usage (For Developers)

The tool can be integrated into other applications:

```python
from src.pii.detector import PIIDetector
from src.pii.anonymizer import PIIAnonymizer

# Initialize components
detector = PIIDetector()
anonymizer = PIIAnonymizer()

# Detect PII in text
detections = detector.detect_pii("Contact john@example.com")

# Anonymize detected PII
for pii_type, value in detections:
    masked = anonymizer.mask_pii(pii_type, value)
    print(f"{value} → {masked}")
```

## Support and Feedback

For additional support:
1. Check the installation guide: `docs/installation.md`
2. Review API documentation: `docs/api.md`
3. Run tests to verify functionality: `python -m pytest tests/`
