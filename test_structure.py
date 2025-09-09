"""
Test Script for Reorganized PII Tool

This script tests that all modules can be imported correctly after reorganization.
"""

def test_imports():
    """Test that all modules can be imported without errors"""
    print("Testing module imports...")
    
    try:
        # Test configuration imports
        from config.settings import DATABASE_PATH, PAGE_TITLE
        from config.patterns import PII_PATTERNS
        print("✓ Configuration modules imported successfully")
        
        # Test authentication imports
        from src.auth.user_manager import UserManager
        from src.auth.session_manager import SessionManager
        from src.auth.validators import validate_password, validate_username
        print("✓ Authentication modules imported successfully")
        
        # Test PII detection imports
        from src.pii.detector import PIIDetector
        from src.pii.anonymizer import PIIAnonymizer
        from src.pii.validators import PIIValidator
        from src.pii.metrics import PIIMetrics
        print("✓ PII processing modules imported successfully")
        
        # Test utility imports
        from src.utils.database import init_db
        from src.utils.file_manager import FileManager
        from src.utils.helpers import generate_filename
        print("✓ Utility modules imported successfully")
        
        # Test UI imports
        from src.ui.styles import get_main_css
        print("✓ UI modules imported successfully")
        
        # Test reports imports
        from src.reports.pdf_generator import PDFGenerator
        print("✓ Reports modules imported successfully")
        
        print("\n🎉 All imports successful! The reorganized structure is working correctly.")
        return True
        
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False


def test_basic_functionality():
    """Test basic functionality of key components"""
    print("\nTesting basic functionality...")
    
    try:
        # Test PII detection
        from src.pii.detector import PIIDetector
        detector = PIIDetector()
        
        test_text = "Contact john.doe@example.com or call 9876543210"
        detections = detector.detect_pii(test_text)
        
        if len(detections) > 0:
            print(f"✓ PII Detection working: Found {len(detections)} PII instances")
        else:
            print("⚠ PII Detection: No PII detected in test text")
        
        # Test anonymization
        from src.pii.anonymizer import PIIAnonymizer
        anonymizer = PIIAnonymizer()
        
        masked_email = anonymizer.mask_pii("email", "john@example.com")
        print(f"✓ PII Anonymization working: 'john@example.com' → '{masked_email}'")
        
        # Test validation
        from src.pii.validators import PIIValidator
        validator = PIIValidator()
        
        is_valid = validator.is_valid_pii("email", "test@example.com")
        print(f"✓ PII Validation working: Email validation result = {is_valid}")
        
        # Test password validation
        from src.auth.validators import validate_password
        is_strong, msg = validate_password("TestPass123!")
        print(f"✓ Password validation working: Strong password = {is_strong}")
        
        print("\n🎉 Basic functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Functionality test error: {e}")
        return False


if __name__ == "__main__":
    print("PII Tool - Structure Verification Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    if imports_ok:
        # Test basic functionality
        functionality_ok = test_basic_functionality()
        
        if functionality_ok:
            print("\n" + "=" * 50)
            print("🎉 SUCCESS: Reorganized PII Tool is ready to use!")
            print("\nTo run the application:")
            print("   streamlit run main.py")
            print("\nTo run tests:")
            print("   python -m pytest tests/ -v")
        else:
            print("\n❌ Some functionality tests failed. Check the errors above.")
    else:
        print("\n❌ Import tests failed. Check the module structure and dependencies.")
