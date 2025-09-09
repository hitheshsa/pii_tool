"""
User Management Module

Handles user creation, authentication, and management operations.
"""

import hashlib
import sqlite3
import secrets
import os
from typing import Optional, List, Tuple
from config.settings import DATABASE_PATH, DEFAULT_ADMIN_USERNAME


class UserManager:
    """Manages user operations including creation, authentication, and deletion"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
    
    def create_user(self, username: str, password: str) -> bool:
        """Create a new user with hashed password"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Hash the password
            hashed_password = self._hash_password(password)
            
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
                      (username, hashed_password))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # Username already exists
        finally:
            conn.close()
    
    def verify_user(self, username: str, password: str) -> bool:
        """Verify user credentials"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Hash the provided password
            hashed_password = self._hash_password(password)
            
            c.execute("SELECT * FROM users WHERE username = ? AND password = ?", 
                      (username, hashed_password))
            user = c.fetchone()
            return user is not None
        finally:
            conn.close()
    
    def get_all_users(self) -> List[Tuple]:
        """Get all users from the database (admin only)"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("SELECT id, username, password FROM users")
            users = c.fetchall()
            return users
        finally:
            conn.close()
    
    def delete_user(self, user_id: int) -> bool:
        """Delete a user from the database (admin only)"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            deleted = conn.total_changes > 0
            return deleted
        finally:
            conn.close()
    
    def create_admin_user(self) -> Optional[str]:
        """Create default admin user if not exists"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Check if admin user already exists
            c.execute("SELECT 1 FROM users WHERE username = ?", (DEFAULT_ADMIN_USERNAME,))
            if c.fetchone() is not None:
                return None  # Admin already exists
            
            # Generate admin password
            admin_password = os.getenv("ADMIN_PASSWORD")
            if not admin_password:
                admin_password = secrets.token_urlsafe(12)
            
            # Create admin user
            hashed_password = self._hash_password(admin_password)
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                      (DEFAULT_ADMIN_USERNAME, hashed_password))
            conn.commit()
            
            return admin_password
        except sqlite3.IntegrityError:
            return None  # Admin already exists (race condition)
        finally:
            conn.close()
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
