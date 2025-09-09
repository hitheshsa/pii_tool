"""
Validation Functions

Contains functions for validating user inputs and credentials.
"""

from config.settings import (
    PASSWORD_MIN_LENGTH,
    REQUIRE_UPPERCASE,
    REQUIRE_LOWERCASE,
    REQUIRE_SPECIAL_CHAR,
    SPECIAL_CHARACTERS
)


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password strength
    Returns (is_valid, message)
    """
    if len(password) < PASSWORD_MIN_LENGTH:
        return False, f"Password must be at least {PASSWORD_MIN_LENGTH} characters long"
    
    if REQUIRE_UPPERCASE and not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
        
    if REQUIRE_LOWERCASE and not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
        
    if REQUIRE_SPECIAL_CHAR and not any(c in SPECIAL_CHARACTERS for c in password):
        return False, f"Password must contain at least one special character ({SPECIAL_CHARACTERS})"
        
    return True, "Password is strong"


def validate_username(username: str) -> tuple[bool, str]:
    """
    Validate username format
    Returns (is_valid, message)
    """
    if not username or len(username.strip()) == 0:
        return False, "Username cannot be empty"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 50:
        return False, "Username must be less than 50 characters"
    
    # Check for valid characters (alphanumeric and underscore)
    if not username.replace('_', '').isalnum():
        return False, "Username can only contain letters, numbers, and underscores"
    
    return True, "Username is valid"
