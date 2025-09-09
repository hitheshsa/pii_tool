"""
Admin Panel Module

Provides administrative interface for user and data management.
"""

import time
import os
import streamlit as st
from src.auth.user_manager import UserManager
from src.utils.database import (
    get_all_deidentified_data, delete_deidentified_data,
    get_all_uploaded_data, delete_uploaded_data,
    get_access_logs, delete_all_access_logs,
    save_access_log
)


def show_admin_panel(session_manager):
    """Display admin panel with management capabilities"""
    st.title("Admin Panel")
    
    # Logout button in main area
    if st.button("Logout", key="admin_logout"):
        try:
            save_access_log(session_manager.get_current_user(), "Logout")
        except Exception:
            pass
        
        session_manager.logout()
        
        # Redirect to clean URL
        st.markdown("""
        <script>
        const currentUrl = window.location.href.split('?')[0];
        window.location.href = currentUrl;
        </script>
        """, unsafe_allow_html=True)
        st.stop()
    
    # Admin tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "User Management", 
        "Uploaded Data", 
        "Processed Data", 
        "User Logs"
    ])
    
    with tab1:
        _show_user_management()
    
    with tab2:
        _show_uploaded_data_management()
    
    with tab3:
        _show_processed_data_management()
    
    with tab4:
        _show_user_logs_management()


def _show_user_management():
    """Show user management interface"""
    st.write("### User Management")
    
    user_manager = UserManager()
    users = user_manager.get_all_users()
    
    if not users:
        st.info("No users found.")
        return
    
    st.write("**Registered Users:**")
    for user in users:
        col1, col2, col3 = st.columns([3, 5, 2])
        with col1:
            st.write(f"ID: {user[0]}")
        with col2:
            st.write(f"Username: {user[1]}")
        with col3:
            if user[1] != "admin":  # Prevent deleting admin account
                if st.button("Delete", key=f"delete_user_{user[0]}"):
                    if user_manager.delete_user(user[0]):
                        st.success(f"User {user[1]} deleted!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Failed to delete user")


def _show_uploaded_data_management():
    """Show uploaded data management interface"""
    uploaded_records = get_all_uploaded_data()
    
    # Bulk actions
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("**Uploaded Data Records**")
    with col2:
        if st.button("🧹 Clear All", key="clear_all_uploaded"):
            if uploaded_records:
                # Delete all records and files
                deleted_count = 0
                files_deleted = 0
                
                for record in uploaded_records:
                    if delete_uploaded_data(record[0]):
                        deleted_count += 1
                    
                    # Delete actual file
                    if record[7] and os.path.exists(record[7]):
                        try:
                            os.remove(record[7])
                            files_deleted += 1
                        except:
                            pass
                
                st.success(f"Cleared {deleted_count} records and {files_deleted} files.")
                time.sleep(1)
                st.rerun()
            else:
                st.info("No data to clear.")
    
    if not uploaded_records:
        st.info("No uploaded data found.")
        return
    
    # Show records
    for record in uploaded_records:
        with st.expander(f"{record[2]} - {record[1]} ({record[6].split()[0]})", expanded=False):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**User:** {record[1]}")
                st.write(f"**File:** {record[2]}")
                st.write(f"**Size:** {record[3] / 1024:.1f} KB")
                st.write(f"**Rows:** {record[4]}, **Columns:** {record[5]}")
                st.write(f"**Uploaded:** {record[6]} IST")
            
            with col2:
                # Download button
                if record[7] and os.path.exists(record[7]):
                    with open(record[7], "rb") as f:
                        st.download_button(
                            "Download", 
                            f, 
                            file_name=record[2], 
                            key=f"dl_orig_{record[0]}"
                        )
                else:
                    st.write("File not available")
                
                # Delete button
                if st.button("🗑️ Delete", key=f"del_upload_{record[0]}", use_container_width=True):
                    if delete_uploaded_data(record[0]):
                        # Delete actual file
                        if record[7] and os.path.exists(record[7]):
                            try:
                                os.remove(record[7])
                            except:
                                pass
                        st.success("Record deleted!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Failed to delete record")


def _show_processed_data_management():
    """Show processed data management interface"""
    data_records = get_all_deidentified_data()
    
    # Bulk actions
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("**De-identified Data Records**")
    with col2:
        if st.button("🧹 Clear All", key="clear_all_processed"):
            if data_records:
                deleted_count = 0
                files_deleted = 0
                
                for record in data_records:
                    if delete_deidentified_data(record[0]):
                        deleted_count += 1
                        files_deleted += 1
                
                st.success(f"Cleared {deleted_count} records and {files_deleted} files.")
                time.sleep(1)
                st.rerun()
            else:
                st.info("No data to clear.")
    
    if not data_records:
        st.info("No de-identified data records found.")
        return
    
    # Show records
    for record in data_records:
        col1, col2, col3, col4, col5, col6 = st.columns([1, 2, 3, 3, 2, 2])
        with col1:
            st.write(f"ID: {record[0]}")
        with col2:
            st.write(f"User: {record[1]}")
        with col3:
            st.write(f"File: {record[2]}")
        with col4:
            st.write(f"Time: {record[3]} IST")
        with col5:
            if os.path.exists(record[4]):
                with open(record[4], "rb") as f:
                    st.download_button(
                        "Download", 
                        f, 
                        file_name=record[2], 
                        key=f"dl_{record[0]}"
                    )
            else:
                st.write("File missing")
        with col6:
            if st.button("Delete", key=f"del_data_{record[0]}"):
                if delete_deidentified_data(record[0]):
                    st.success("Record deleted!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Failed to delete record")


def _show_user_logs_management():
    """Show user access logs management interface"""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.write("**Access Logs**")
        st.caption("Login/Signup/Logout activities")
    
    with col2:
        if st.button("🧹 Clear All Logs", key="clear_access_logs"):
            count = delete_all_access_logs()
            st.success(f"Cleared {count} access logs.")
            time.sleep(1)
            st.rerun()
    
    # Show logs
    logs = get_access_logs()
    filtered_logs = [log for log in logs if log[2] in ("Signup", "Login", "Logout")]
    
    if not filtered_logs:
        st.info("No access logs found.")
    else:
        st.write("**Recent User Activities:**")
        for log in filtered_logs:
            st.write(f"🕒 {log[3]} — 👤 {log[1]} — 📝 {log[2]}")
