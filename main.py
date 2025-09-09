"""
PII De-Identification Tool - Main Entry Point

This is the main entry point for the PII De-Identification Tool.
A comprehensive application for detecting and anonymizing sensitive data.

Author: PII Tool Development Team
Version: 2.0.0
"""

import streamlit as st
from src.auth.session_manager import SessionManager
from src.ui.login_page import show_login_page
from src.ui.main_app import main_app
from src.utils.database import init_db


def main():
    """Main application entry point"""
    # Configure Streamlit page
    st.set_page_config(
        page_title="PII De-Identification Tool", 
        layout="wide", 
        initial_sidebar_state="expanded",
        page_icon="🔒"
    )
    
    # Initialize database
    init_db()
    
    # Initialize session manager
    session_manager = SessionManager()
    
    # Check authentication status
    if not session_manager.is_authenticated():
        show_login_page(session_manager)
    else:
        main_app(session_manager)


if __name__ == "__main__":
    main()
