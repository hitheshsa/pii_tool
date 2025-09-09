"""
Authentication Module Tests

Tests for user management and session handling functionality.
"""

import unittest
import tempfile
import os
from src.auth.user_manager import UserManager
from src.auth.validators import validate_password, validate_username


class TestUserManager(unittest.TestCase):
    """Test cases for UserManager class"""
    
    def setUp(self):
        """Set up test environment"""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db.close()
        
        # Override database path for testing
        import config.settings
        self.original_db_path = config.settings.DATABASE_PATH
        config.settings.DATABASE_PATH = self.temp_db.name
        
        self.user_manager = UserManager()
        
        # Initialize test database
        from src.utils.database import init_db
        init_db()
    
    def tearDown(self):
        """Clean up test environment"""
        # Restore original database path
        import config.settings
        config.settings.DATABASE_PATH = self.original_db_path
        
        # Remove temporary database file
        os.unlink(self.temp_db.name)
    
    def test_create_user(self):
        """Test user creation"""
        result = self.user_manager.create_user("testuser", "TestPass123!")
        self.assertTrue(result)
        
        # Test duplicate user creation
        result = self.user_manager.create_user("testuser", "TestPass123!")
        self.assertFalse(result)
    
    def test_verify_user(self):
        """Test user verification"""
        # Create user first
        self.user_manager.create_user("testuser", "TestPass123!")
        
        # Test correct credentials
        result = self.user_manager.verify_user("testuser", "TestPass123!")
        self.assertTrue(result)
        
        # Test incorrect password
        result = self.user_manager.verify_user("testuser", "wrongpassword")
        self.assertFalse(result)
        
        # Test non-existent user
        result = self.user_manager.verify_user("nonexistent", "TestPass123!")
        self.assertFalse(result)
    
    def test_get_all_users(self):
        """Test getting all users"""
        # Should have admin user by default
        users = self.user_manager.get_all_users()
        self.assertGreaterEqual(len(users), 1)
        
        # Create test user
        self.user_manager.create_user("testuser", "TestPass123!")
        users = self.user_manager.get_all_users()
        self.assertGreaterEqual(len(users), 2)
    
    def test_delete_user(self):
        """Test user deletion"""
        # Create test user
        self.user_manager.create_user("testuser", "TestPass123!")
        users = self.user_manager.get_all_users()
        
        # Find test user ID
        test_user_id = None
        for user in users:
            if user[1] == "testuser":
                test_user_id = user[0]
                break
        
        self.assertIsNotNone(test_user_id)
        
        # Delete user
        result = self.user_manager.delete_user(test_user_id)
        self.assertTrue(result)
        
        # Verify user is deleted
        result = self.user_manager.verify_user("testuser", "TestPass123!")
        self.assertFalse(result)


class TestValidators(unittest.TestCase):
    """Test cases for validation functions"""
    
    def test_validate_password(self):
        """Test password validation"""
        # Test valid password
        valid, msg = validate_password("TestPass123!")
        self.assertTrue(valid)
        
        # Test too short
        valid, msg = validate_password("Test1!")
        self.assertFalse(valid)
        self.assertIn("8 characters", msg)
        
        # Test no uppercase
        valid, msg = validate_password("testpass123!")
        self.assertFalse(valid)
        self.assertIn("uppercase", msg)
        
        # Test no lowercase
        valid, msg = validate_password("TESTPASS123!")
        self.assertFalse(valid)
        self.assertIn("lowercase", msg)
        
        # Test no special character
        valid, msg = validate_password("TestPass123")
        self.assertFalse(valid)
        self.assertIn("special character", msg)
    
    def test_validate_username(self):
        """Test username validation"""
        # Test valid username
        valid, msg = validate_username("testuser")
        self.assertTrue(valid)
        
        # Test empty username
        valid, msg = validate_username("")
        self.assertFalse(valid)
        self.assertIn("empty", msg)
        
        # Test too short
        valid, msg = validate_username("ab")
        self.assertFalse(valid)
        self.assertIn("3 characters", msg)
        
        # Test too long
        valid, msg = validate_username("a" * 51)
        self.assertFalse(valid)
        self.assertIn("50 characters", msg)
        
        # Test invalid characters
        valid, msg = validate_username("test@user")
        self.assertFalse(valid)
        self.assertIn("letters, numbers, and underscores", msg)


if __name__ == '__main__':
    unittest.main()
