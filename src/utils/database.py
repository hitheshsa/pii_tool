"""
Database Management Module

Handles all database operations including initialization and data management.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional
from config.settings import DATABASE_PATH, IST_TIMEZONE
from src.auth.user_manager import UserManager


def init_db():
    """Initialize SQLite database with all required tables"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        # Create users table
        c.execute('''CREATE TABLE IF NOT EXISTS users
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                      username TEXT UNIQUE, 
                      password TEXT)''')
        
        # Create sessions table
        c.execute('''CREATE TABLE IF NOT EXISTS sessions
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      username TEXT,
                      session_token TEXT,
                      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                      expires_at DATETIME)''')
        
        # Create de-identified data tracking table
        c.execute('''CREATE TABLE IF NOT EXISTS deidentified_data
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      username TEXT,
                      filename TEXT,
                      timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                      filepath TEXT)''')
        
        # Create uploaded data tracking table
        c.execute('''CREATE TABLE IF NOT EXISTS uploaded_data
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      username TEXT,
                      original_filename TEXT,
                      file_size INTEGER,
                      row_count INTEGER,
                      column_count INTEGER,
                      upload_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                      original_data_path TEXT)''')
        
        # Create access logs table
        c.execute('''CREATE TABLE IF NOT EXISTS access_logs
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      username TEXT,
                      action TEXT,
                      timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
        
        conn.commit()
        
        # Create admin user if not exists
        user_manager = UserManager()
        admin_password = user_manager.create_admin_user()
        if admin_password:
            print(f"[SECURITY NOTICE] Admin user created with password: {admin_password}")
        
    except Exception as e:
        print(f"Database initialization error: {e}")
    finally:
        conn.close()


def save_deidentified_data(username: str, filename: str, filepath: str):
    """Save information about de-identified data"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        ist_time = get_ist_time()
        c.execute("INSERT INTO deidentified_data (username, filename, filepath, timestamp) VALUES (?, ?, ?, ?)",
                  (username, filename, filepath, ist_time))
        conn.commit()
    finally:
        conn.close()


def get_all_deidentified_data() -> List[Tuple]:
    """Get all de-identified data records (admin only)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, filename, timestamp, filepath FROM deidentified_data ORDER BY timestamp DESC")
        data = c.fetchall()
        return data
    finally:
        conn.close()


def delete_deidentified_data(record_id: int) -> bool:
    """Delete a de-identified data record (admin only)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        # Get filepath before deleting
        c.execute("SELECT filepath FROM deidentified_data WHERE id = ?", (record_id,))
        result = c.fetchone()
        filepath = result[0] if result else None
        
        # Delete the record
        c.execute("DELETE FROM deidentified_data WHERE id = ?", (record_id,))
        conn.commit()
        deleted = conn.total_changes > 0
        
        # Delete the actual file if it exists
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except:
                pass
        
        return deleted
    finally:
        conn.close()


def save_uploaded_data(username: str, original_filename: str, file_size: int, 
                      row_count: int, column_count: int, original_data_path: str):
    """Save information about uploaded data"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        ist_time = get_ist_time()
        c.execute("""INSERT INTO uploaded_data 
                     (username, original_filename, file_size, row_count, column_count, original_data_path, upload_timestamp) 
                     VALUES (?, ?, ?, ?, ?, ?, ?)""",
                  (username, original_filename, file_size, row_count, column_count, original_data_path, ist_time))
        conn.commit()
    finally:
        conn.close()


def get_all_uploaded_data() -> List[Tuple]:
    """Get all uploaded data records (admin only)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        c.execute("""SELECT id, username, original_filename, file_size, row_count, column_count, 
                            upload_timestamp, original_data_path 
                     FROM uploaded_data ORDER BY upload_timestamp DESC""")
        data = c.fetchall()
        return data
    finally:
        conn.close()


def delete_uploaded_data(record_id: int) -> bool:
    """Delete an uploaded data record (admin only)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM uploaded_data WHERE id = ?", (record_id,))
        conn.commit()
        deleted = conn.total_changes > 0
        return deleted
    finally:
        conn.close()


def save_access_log(username: str, action: str):
    """Save access log (login/signup/logout) with timestamp"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        ist_time = get_ist_time()
        c.execute("INSERT INTO access_logs (username, action, timestamp) VALUES (?, ?, ?)", 
                  (username, action, ist_time))
        conn.commit()
    except Exception:
        pass  # Silently fail for logs
    finally:
        conn.close()


def get_access_logs() -> List[Tuple]:
    """Get all access logs excluding admin"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, action, timestamp FROM access_logs WHERE username <> 'admin' ORDER BY timestamp DESC")
        rows = c.fetchall()
        return rows
    finally:
        conn.close()


def delete_all_access_logs() -> int:
    """Delete all access logs except admin"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM access_logs WHERE username <> 'admin'")
        conn.commit()
        count = conn.total_changes
        return count
    finally:
        conn.close()


def get_ist_time() -> str:
    """Get current time in Indian Standard Time"""
    return datetime.now(IST_TIMEZONE).strftime('%Y-%m-%d %H:%M:%S')
