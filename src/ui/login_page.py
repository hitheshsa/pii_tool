"""
Login Page Module

Handles user authentication interface including login and signup forms.
"""

import time
import streamlit as st
from src.auth.user_manager import UserManager
from src.auth.validators import validate_password, validate_username
from src.utils.database import save_access_log
from .styles import get_main_css, get_login_css


def show_login_page(session_manager):
    """Display the login page with authentication forms"""
    # Apply CSS styles
    st.markdown(get_main_css(), unsafe_allow_html=True)
    st.markdown(get_login_css(), unsafe_allow_html=True)
    
    # Enhanced login page header
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h1 style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent; 
                   background-clip: text; font-size: 3rem; margin-bottom: 1rem;">
            PII De-Identification Tool
        </h1>
        <p style="font-size: 1.2rem; color: #666; margin-bottom: 2rem;">
            Secure • Fast • Reliable PII Detection & Anonymization
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for Login and Sign Up
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        _show_login_form(session_manager)
    
    with tab2:
        _show_signup_form()


def _show_login_form(session_manager):
    """Display the login form"""
    st.markdown("### Welcome Back!")
    
    with st.form("login_form"):
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            username = st.text_input(
                "Username", 
                key="login_username", 
                placeholder="Enter your username"
            )
            password = st.text_input(
                "Password", 
                type="password", 
                key="login_password", 
                placeholder="Enter your password"
            )
            remember_me = st.checkbox(
                "Remember me", 
                help="Keep me logged in across browser sessions"
            )
            login_submitted = st.form_submit_button("Login", use_container_width=True)
        
        if login_submitted:
            if not username or not password:
                st.error("Please fill in all fields")
                return
            
            user_manager = UserManager()
            if user_manager.verify_user(username, password):
                save_access_log(username, "Login")
                session_token = session_manager.login(username)
                
                # Handle remember me functionality
                if remember_me:
                    # Redirect with session token in URL
                    st.markdown(f"""
                    <script>
                    const currentUrl = window.location.href.split('?')[0];
                    const newUrl = currentUrl + '?session_token={session_token}&username={username}';
                    window.location.href = newUrl;
                    </script>
                    """, unsafe_allow_html=True)
                    st.stop()
                
                st.success("Login successful! Welcome back!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid username or password. Please try again.")


def _show_signup_form():
    """Display the signup form"""
    st.markdown("### Create New Account")
    
    # Password requirements info
    st.markdown("""
    <div class="password-requirements">
        <p style="margin-bottom: 0.5rem; font-weight: bold;">Password Requirements:</p>
        <ul>
            <li>Minimum 8 characters</li>
            <li>At least one uppercase letter</li>
            <li>At least one lowercase letter</li>
            <li>At least one special character (!@#$%^&*()_+-=[]{}|;:,.<>?)</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    with st.form("signup_form"):
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            new_username = st.text_input(
                "Choose a username", 
                key="signup_username", 
                placeholder="Enter a unique username"
            )
            new_password = st.text_input(
                "Choose a password", 
                type="password", 
                key="signup_password", 
                placeholder="Create a strong password"
            )
            confirm_password = st.text_input(
                "Confirm password", 
                type="password", 
                key="confirm_password", 
                placeholder="Re-enter your password"
            )
            signup_submitted = st.form_submit_button("Create Account", use_container_width=True)
        
        if signup_submitted:
            if not new_username or not new_password or not confirm_password:
                st.error("Please fill in all fields")
                return
            
            # Validate username
            username_valid, username_msg = validate_username(new_username)
            if not username_valid:
                st.error(username_msg)
                return
            
            # Validate password strength
            password_valid, password_msg = validate_password(new_password)
            if not password_valid:
                st.error(password_msg)
                return
            
            # Check password confirmation
            if new_password != confirm_password:
                st.error("Passwords do not match")
                return
            
            # Create user
            user_manager = UserManager()
            if user_manager.create_user(new_username, new_password):
                save_access_log(new_username, "Signup")
                st.success("Account created successfully! Please log in.")
                time.sleep(2)
                st.rerun()
            else:
                st.error("Username already exists. Please choose a different username.")
