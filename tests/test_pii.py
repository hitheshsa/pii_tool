"""
PII Module Tests

Tests for PII detection, validation, and anonymization functionality.
"""

import unittest
import pandas as pd
from src.pii.detector import PIIDetector
from src.pii.anonymizer import PIIAnonymizer
from src.pii.validators import PIIValidator
from src.pii.metrics import PIIMetrics


class TestPIIDetector(unittest.TestCase):
    """Test cases for PIIDetector class"""
    
    def setUp(self):
        """Set up test environment"""
        self.detector = PIIDetector()
    
    def test_detect_email(self):
        """Test email detection"""
        text = "Contact us at john.doe@example.com for more information"
        results = self.detector.detect_pii(text)
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "email")
        self.assertEqual(results[0][1], "john.doe@example.com")
    
    def test_detect_phone(self):
        """Test phone number detection"""
        text = "Call me at 9876543210"
        results = self.detector.detect_pii(text)
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "phone")
        self.assertEqual(results[0][1], "9876543210")
    
    def test_detect_pan(self):
        """Test PAN detection"""
        text = "My PAN is ABCDE1234F"
        results = self.detector.detect_pii(text)
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "pan")
        self.assertEqual(results[0][1], "ABCDE1234F")
    
    def test_detect_multiple_pii(self):
        """Test detection of multiple PII types"""
        text = "Contact John at john@example.com or call 9876543210"
        results = self.detector.detect_pii(text)
        
        self.assertEqual(len(results), 2)
        pii_types = [result[0] for result in results]
        self.assertIn("email", pii_types)
        self.assertIn("phone", pii_types)
    
    def test_no_pii_detection(self):
        """Test when no PII is present"""
        text = "This is just regular text with no sensitive information"
        results = self.detector.detect_pii(text)
        
        self.assertEqual(len(results), 0)


class TestPIIAnonymizer(unittest.TestCase):
    """Test cases for PIIAnonymizer class"""
    
    def setUp(self):
        """Set up test environment"""
        self.anonymizer = PIIAnonymizer()
    
    def test_mask_email(self):
        """Test email masking"""
        email = "john.doe@example.com"
        masked = self.anonymizer.mask_pii("email", email)
        
        self.assertIn("****", masked)
        self.assertIn("@example.com", masked)
        self.assertTrue(masked.startswith("j"))
    
    def test_mask_phone(self):
        """Test phone masking"""
        phone = "9876543210"
        masked = self.anonymizer.mask_pii("phone", phone)
        
        self.assertIn("XXXX", masked)
        self.assertTrue(masked.endswith("3210"))
    
    def test_anonymize_email(self):
        """Test email anonymization"""
        email = "john.doe@example.com"
        anonymized = self.anonymizer.anonymize_pii("email", email)
        
        self.assertNotEqual(email, anonymized)
        self.assertIn("@", anonymized)
        self.assertTrue(anonymized.endswith(".com"))
    
    def test_pseudo_anonymize_consistency(self):
        """Test that pseudo-anonymization is consistent"""
        email = "john.doe@example.com"
        
        pseudo1 = self.anonymizer.pseudo_anonymize_pii("email", email)
        pseudo2 = self.anonymizer.pseudo_anonymize_pii("email", email)
        
        self.assertEqual(pseudo1, pseudo2)
    
    def test_mask_dataframe(self):
        """Test DataFrame masking"""
        df = pd.DataFrame({
            'name': ['John Doe', 'Jane Smith'],
            'email': ['john@example.com', 'jane@example.com'],
            'phone': ['9876543210', '9123456789']
        })
        
        masked_df = self.anonymizer.mask_dataframe(df)
        
        # Check that emails are masked
        self.assertIn("****", masked_df.iloc[0]['email'])
        self.assertIn("****", masked_df.iloc[1]['email'])
        
        # Check that names are unchanged (no PII detected)
        self.assertEqual(masked_df.iloc[0]['name'], 'John Doe')


class TestPIIValidator(unittest.TestCase):
    """Test cases for PIIValidator class"""
    
    def setUp(self):
        """Set up test environment"""
        self.validator = PIIValidator()
    
    def test_validate_email_valid(self):
        """Test validation of valid emails"""
        valid_emails = [
            "test@example.com",
            "user.name@domain.org",
            "user+tag@example.co.uk"
        ]
        
        for email in valid_emails:
            with self.subTest(email=email):
                self.assertTrue(self.validator.is_valid_pii("email", email))
    
    def test_validate_email_invalid(self):
        """Test validation of invalid emails"""
        invalid_emails = [
            "invalid.email",
            "@example.com",
            "user@",
            "user..name@example.com"
        ]
        
        for email in invalid_emails:
            with self.subTest(email=email):
                self.assertFalse(self.validator.is_valid_pii("email", email))
    
    def test_validate_phone_valid(self):
        """Test validation of valid phone numbers"""
        valid_phones = ["9876543210", "8123456789", "7000000000"]
        
        for phone in valid_phones:
            with self.subTest(phone=phone):
                self.assertTrue(self.validator.is_valid_pii("phone", phone))
    
    def test_validate_phone_invalid(self):
        """Test validation of invalid phone numbers"""
        invalid_phones = ["1234567890", "0123456789", "12345"]
        
        for phone in invalid_phones:
            with self.subTest(phone=phone):
                self.assertFalse(self.validator.is_valid_pii("phone", phone))


class TestPIIMetrics(unittest.TestCase):
    """Test cases for PIIMetrics class"""
    
    def setUp(self):
        """Set up test environment"""
        self.metrics = PIIMetrics()
    
    def test_update_metrics(self):
        """Test metrics updating"""
        self.metrics.update_metrics('TP', 5)
        self.metrics.update_metrics('FP', 2)
        self.metrics.update_metrics('TN', 10)
        self.metrics.update_metrics('FN', 3)
        
        self.assertEqual(self.metrics.metrics['TP'], 5)
        self.assertEqual(self.metrics.metrics['FP'], 2)
        self.assertEqual(self.metrics.metrics['TN'], 10)
        self.assertEqual(self.metrics.metrics['FN'], 3)
    
    def test_compute_accuracy_metrics(self):
        """Test accuracy computation"""
        self.metrics.update_metrics('TP', 8)
        self.metrics.update_metrics('FP', 2)
        self.metrics.update_metrics('TN', 15)
        self.metrics.update_metrics('FN', 5)
        
        computed = self.metrics.compute_accuracy_metrics()
        
        # Total samples = 8 + 2 + 15 + 5 = 30
        # Accuracy = (8 + 15) / 30 = 23/30 = 76.67%
        self.assertEqual(computed['total_samples'], 30)
        self.assertAlmostEqual(computed['accuracy'], 76.67, places=1)
        
        # Precision = 8 / (8 + 2) = 8/10 = 80%
        self.assertAlmostEqual(computed['precision'], 80.0, places=1)
        
        # Recall = 8 / (8 + 5) = 8/13 = 61.54%
        self.assertAlmostEqual(computed['recall'], 61.54, places=1)
    
    def test_reset_metrics(self):
        """Test metrics reset"""
        self.metrics.update_metrics('TP', 5)
        self.metrics.reset_metrics()
        
        self.assertEqual(self.metrics.metrics['TP'], 0)
        self.assertEqual(len(self.metrics.metric_data['TP']), 0)
    
    def test_get_accuracy_grade(self):
        """Test accuracy grading"""
        self.assertEqual(self.metrics.get_accuracy_grade(97), "A+ (Excellent)")
        self.assertEqual(self.metrics.get_accuracy_grade(92), "A (Very Good)")
        self.assertEqual(self.metrics.get_accuracy_grade(87), "B+ (Good)")
        self.assertEqual(self.metrics.get_accuracy_grade(55), "F (Fail)")


if __name__ == '__main__':
    unittest.main()
