# Quick Installation Guide

> 📋 **For detailed setup instructions, see [setup.md](setup.md)**

## Prerequisites

- **Python 3.8+** - Download from [python.org](https://www.python.org/downloads/)
- **pip** - Usually included with Python

## Quick Install

### 1. Download & Navigate
```bash
# Download/clone the project
cd pii_tool
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Application
```bash
streamlit run main.py
```

### 4. Access Application
- Open browser to: `http://localhost:8501`
- Create your first admin account
- Start processing PII data!

## Verification

Test your installation:
```bash
python -m pytest tests/ -v
```

## Need Help?

- **Detailed Setup**: See [setup.md](setup.md) for comprehensive instructions
- **Usage Guide**: See [usage.md](usage.md) for how to use the application
- **Troubleshooting**: Check the troubleshooting section in [setup.md](setup.md)

The application will open in your default web browser at `http://localhost:8501`.

## First Run Setup

1. **Admin Account**: On first run, an admin account will be created automatically
   - Username: `admin`
   - Password: Will be displayed in the console output

2. **Database**: SQLite database (`users.db`) will be created automatically

3. **Directories**: Required directories will be created:
   - `data/uploads/` - For uploaded files
   - `data/processed/` - For processed files
   - `data/reports/` - For generated reports

## Troubleshooting

### Common Issues

**Import Errors:**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

**Port Already in Use:**
- Run with different port: `streamlit run main.py --server.port 8502`

**Database Errors:**
- Delete `users.db` and restart the application to recreate database

**Permission Errors:**
- Ensure write permissions in the application directory
- On Windows, try running as administrator

### Getting Help

1. Check the logs in the terminal/console
2. Refer to the usage guide: `docs/usage.md`
3. Check test results: `python -m pytest tests/ -v`

## Configuration

The application can be configured by modifying files in the `config/` directory:

- `config/settings.py` - Application settings
- `config/patterns.py` - PII detection patterns

## Security Considerations

1. **Database Security**: The SQLite database contains hashed passwords
2. **File Storage**: Uploaded files are stored locally in `data/` directory
3. **Admin Password**: Change the default admin password on first login
4. **Network Security**: Use HTTPS in production environments

## Performance Optimization

For large datasets:
1. Increase `CHUNK_SIZE` in `config/settings.py`
2. Reduce `MAX_ROWS_DISPLAY` for faster preview
3. Consider using a more powerful database for production use
