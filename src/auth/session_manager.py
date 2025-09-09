"""
Session Management Module

Handles user session creation, verification, and cleanup.
"""

import hashlib
import time
import sqlite3
import streamlit as st
from datetime import datetime, timedelta
from typing import Optional
from config.settings import DATABASE_PATH, SESSION_TIMEOUT_HOURS


class SessionManager:
    """Manages user sessions with token-based authentication"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self._init_session_state()
    
    def _init_session_state(self):
        """Initialize session state variables"""
        if 'logged_in' not in st.session_state:
            st.session_state.logged_in = False
        if 'username' not in st.session_state:
            st.session_state.username = None
        if 'session_token' not in st.session_state:
            st.session_state.session_token = None
    
    def is_authenticated(self) -> bool:
        """Check if user is currently authenticated"""
        # Check URL parameters for session token
        self._check_url_session()
        return st.session_state.logged_in
    
    def login(self, username: str) -> str:
        """Create a new session for the user"""
        session_token = self._create_session(username)
        st.session_state.logged_in = True
        st.session_state.username = username
        st.session_state.session_token = session_token
        return session_token
    
    def logout(self):
        """Logout user and clean up session"""
        if st.session_state.get('session_token'):
            self._delete_session(st.session_state.session_token)
        
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.session_token = None
    
    def get_current_user(self) -> Optional[str]:
        """Get current authenticated username"""
        return st.session_state.get('username')
    
    def is_admin(self) -> bool:
        """Check if current user is admin"""
        return st.session_state.get('username') == 'admin'
    
    def _check_url_session(self):
        """Check for session token in URL parameters"""
        query_params = st.query_params
        if 'session_token' in query_params and 'username' in query_params:
            session_token = query_params['session_token']
            username = query_params['username']
            
            if session_token and username and self._verify_session(session_token, username):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.session_token = session_token
                # Clear URL parameters
                st.query_params.clear()
                st.rerun()
            else:
                # Invalid session, clear URL parameters
                st.query_params.clear()
                st.rerun()
    
    def _create_session(self, username: str) -> str:
        """Create a new session token"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Create sessions table if it doesn't exist
            c.execute('''CREATE TABLE IF NOT EXISTS sessions
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          username TEXT,
                          session_token TEXT,
                          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                          expires_at DATETIME)''')
            
            # Generate session token
            session_token = hashlib.sha256(f"{username}{time.time()}".encode()).hexdigest()[:16]
            
            # Set expiration time
            expires_at = (datetime.now() + timedelta(hours=SESSION_TIMEOUT_HOURS)).strftime('%Y-%m-%d %H:%M:%S')
            
            # Save session
            c.execute("INSERT INTO sessions (username, session_token, expires_at) VALUES (?, ?, ?)",
                      (username, session_token, expires_at))
            
            # Clean up expired sessions
            c.execute("DELETE FROM sessions WHERE expires_at < datetime('now')")
            
            conn.commit()
            return session_token
        finally:
            conn.close()
    
    def _verify_session(self, session_token: str, username: str) -> bool:
        """Verify if a session token is valid"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute("SELECT * FROM sessions WHERE session_token = ? AND username = ? AND expires_at > datetime('now')",
                      (session_token, username))
            session = c.fetchone()
            
            return session is not None
        finally:
            conn.close()
    
    def _delete_session(self, session_token: str):
        """Delete a session token"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute("DELETE FROM sessions WHERE session_token = ?", (session_token,))
            conn.commit()
        finally:
            conn.close()
