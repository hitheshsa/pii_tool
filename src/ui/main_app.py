"""
Main Application Interface

Contains the main application interface for authenticated users.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time
import io
import hashlib
from src.pii.detector import PIIDetector
from src.pii.anonymizer import PIIAnonymizer
from src.pii.validators import PIIValidator
from src.pii.metrics import PIIMetrics
from src.utils.database import save_access_log, save_deidentified_data, save_uploaded_data
from src.utils.file_manager import FileManager
from src.utils.helpers import format_number
from src.reports.pdf_generator import PDFGenerator
from .admin_panel import show_admin_panel
from .styles import get_main_css


def main_app(session_manager):
    """Main application interface for authenticated users"""
    # Apply CSS styles
    st.markdown(get_main_css(), unsafe_allow_html=True)
    
    # Check if user is admin
    if session_manager.is_admin():
        show_admin_panel(session_manager)
        return
    
    # Show main application for regular users
    _show_main_interface(session_manager)


def _show_main_interface(session_manager):
    """Display the main application interface"""
    # Enhanced main title
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0; margin-bottom: 2rem;">
        <h1 style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent; 
                   background-clip: text; font-size: 2.5rem; margin-bottom: 0.5rem;">
            Sensitive PII Detection & De-Identification Tool
        </h1>
    </div>
    """, unsafe_allow_html=True)
    
    # Enhanced sidebar with user info
    _show_sidebar(session_manager)
    
    # Main file upload and processing interface
    _show_file_processing_interface(session_manager)


def _show_sidebar(session_manager):
    """Display sidebar with user information and controls"""
    with st.sidebar:
        st.markdown("### User Dashboard")
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); 
                    padding: 1rem; border-radius: 10px; margin-bottom: 1rem;">
            <p style="margin: 0; font-weight: 600; color: #495057;">
                Welcome, <strong>{session_manager.get_current_user()}</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Logout", use_container_width=True):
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

        # Add helpful info
        st.markdown("---")
        st.markdown("### Quick Stats")
        st.info("**Tip**: Upload CSV files to detect and anonymize PII data automatically")


def _show_file_processing_interface(session_manager):
    """Display file upload and processing interface"""
    # File upload section
    st.markdown("### Upload Your Data")
    uploaded_file = st.file_uploader(
        "Choose a CSV file to analyze", 
        type=["csv"],
        help="Upload a CSV file containing data you want to scan for PII"
    )

    if uploaded_file:
        _process_uploaded_file(uploaded_file, session_manager)
    else:
        # Enhanced empty state
        st.markdown("""
        <div style="text-align: center; padding: 3rem 0; color: #666;">
            <h3>Ready to Analyze Your Data</h3>
            <p style="font-size: 1.1rem; margin: 1rem 0;">
                Upload a CSV file to begin PII detection and de-identification
            </p>
            <p style="color: #999;">
                Supported formats: CSV files with text data
            </p>
        </div>
        """, unsafe_allow_html=True)


def _process_uploaded_file(uploaded_file, session_manager):
    """Process uploaded file and show results"""
    # Initialize processors
    file_manager = FileManager()
    detector = PIIDetector()
    anonymizer = PIIAnonymizer()
    validator = PIIValidator()
    metrics = PIIMetrics()
    
    # Handle file persistence
    if 'processed_upload_hashes' not in st.session_state:
        st.session_state.processed_upload_hashes = set()

    file_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(file_bytes).hexdigest()

    # Read DataFrame
    df = file_manager.read_csv_from_bytes(file_bytes)
    if df is None:
        st.error("Error reading CSV file. Please check the file format.")
        return

    # Save file info only once
    if file_hash not in st.session_state.processed_upload_hashes:
        original_data_path = file_manager.save_uploaded_file(uploaded_file, session_manager.get_current_user())
        
        if original_data_path:
            save_uploaded_data(
                username=session_manager.get_current_user(),
                original_filename=uploaded_file.name,
                file_size=uploaded_file.size,
                row_count=len(df),
                column_count=len(df.columns),
                original_data_path=original_data_path
            )
            save_access_log(session_manager.get_current_user(), f"Uploaded: {uploaded_file.name}")
        
        st.session_state.processed_upload_hashes.add(file_hash)
    
    # Show data preview
    _show_data_preview(df, uploaded_file, anonymizer)
    
    # Method selection
    method = _show_method_selection()
    
    # Process data and show results
    _process_and_show_results(df, method, detector, anonymizer, validator, metrics, 
                             uploaded_file, session_manager, file_manager)


def _show_data_preview(df, uploaded_file, anonymizer):
    """Show data preview and basic masked version"""
    st.markdown("### Data Preview")
    
    # Progress simulation
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("Processing uploaded data...")
    progress_bar.progress(25)
    time.sleep(0.3)
    
    status_text.text("Analyzing data structure...")
    progress_bar.progress(50)
    time.sleep(0.3)
    
    status_text.text("Data loaded successfully!")
    progress_bar.progress(100)
    time.sleep(0.3)
    
    progress_bar.empty()
    status_text.empty()
    
    # Show data info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Rows", format_number(len(df)))
    with col2:
        st.metric("Columns", len(df.columns))
    with col3:
        st.metric("File Size", f"{uploaded_file.size / 1024:.1f} KB")
    
    st.dataframe(df, use_container_width=True)
    
    # Show masked preview
    masked_df = anonymizer.mask_dataframe(df)
    st.markdown("### Masked Data Preview")
    st.dataframe(masked_df, use_container_width=True)

    csv_bytes = masked_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download Masked CSV (Quick Mask)",
        csv_bytes,
        file_name=f"Masked_{uploaded_file.name}",
        mime="text/csv",
        use_container_width=True
    )


def _show_method_selection():
    """Show de-identification method selection"""
    st.markdown("### Choose De-identification Method")
    method = st.radio(
        "Select your preferred de-identification approach:",
        ["Masking", "Anonymization", "Pseudo-Anonymization", "Selective"],
        horizontal=True,
        help="Masking: Hide parts of PII (XXXX). Anonymization: Replace with random strings. Pseudo-Anonymization: Replace with consistent fake values. Selective: Use field-specific rules."
    )
    return method


def _process_and_show_results(df, method, detector, anonymizer, validator, metrics, 
                             uploaded_file, session_manager, file_manager):
    """Process data with selected method and show results"""
    # Process dataframe
    deidentified_data, pii_summary = _process_dataframe(
        df, method, detector, anonymizer, validator, metrics
    )
    
    # Show results
    st.markdown("### De-Identified Data Preview")
    st.success("PII detection and de-identification completed successfully!")
    st.dataframe(deidentified_data, use_container_width=True)
    
    # Show metrics
    _show_detection_metrics(metrics)
    
    # Show download options
    _show_download_options(deidentified_data, metrics, pii_summary, 
                          session_manager, file_manager)
    
    # Show PII summary
    if pii_summary:
        _show_pii_summary(pii_summary)


def _process_dataframe(df, method, detector, anonymizer, validator, metrics):
    """Process dataframe with selected method"""
    deidentified_data = df.copy()
    pii_summary = {}
    
    # Reset metrics
    metrics.reset_metrics()
    
    # Process each cell
    for col in df.columns:
        col_pii_count = 0
        for idx, value in enumerate(df[col].astype(str)):
            detections = detector.detect_pii(value)
            has_ground_truth = validator.any_true_pii(value)
            has_detection = bool(detections)
            
            # Update metrics
            if has_detection:
                valid_detection = any(validator.is_valid_pii(d[0], d[1]) for d in detections)
                
                if valid_detection and has_ground_truth:
                    metrics.update_metrics('TP', 1, (idx, col, value, detections))
                elif valid_detection and not has_ground_truth:
                    metrics.update_metrics('FP', 1, (idx, col, value, detections))
                elif not valid_detection and has_ground_truth:
                    metrics.update_metrics('FN', 1, (idx, col, value, "Missed PII"))
                else:
                    metrics.update_metrics('FP', 1, (idx, col, value, detections))
            else:
                if has_ground_truth:
                    metrics.update_metrics('FN', 1, (idx, col, value, "Missed PII"))
                else:
                    metrics.update_metrics('TN', 1, (idx, col, value))
            
            # Apply de-identification
            if has_detection:
                original_value = value
                valid_detections = [(t, v) for t, v in detections if validator.is_valid_pii(t, v)]
                
                for pii_type, match in valid_detections:
                    if method == "Selective":
                        new_value = anonymizer.selective_deidentify(pii_type, match)
                    elif method == "Anonymization":
                        new_value = anonymizer.anonymize_pii(pii_type, match)
                    elif method == "Masking":
                        new_value = anonymizer.mask_pii(pii_type, match)
                    else:
                        new_value = anonymizer.pseudo_anonymize_pii(pii_type, match)
                    
                    original_value = original_value.replace(match, new_value)
                    col_pii_count += 1
                
                deidentified_data.at[idx, col] = original_value
        
        if col_pii_count > 0:
            pii_summary[col] = col_pii_count
    
    return deidentified_data, pii_summary


def _show_detection_metrics(metrics):
    """Show detection performance metrics"""
    st.markdown("### Detection Performance Metrics")
    
    # Get metrics data
    metrics_data = metrics.compute_accuracy_metrics()
    
    # Show basic metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card metric-tp" style="text-align: center; padding: 0.5rem;">
            <h4 style="margin: 0; color: #2ca02c; font-size: 0.9rem;">True Positives</h4>
            <h3 style="margin: 0.3rem 0; color: #2ca02c; font-size: 1.5rem;">{metrics_data['tp']}</h3>
            <p style="margin: 0; font-size: 0.7rem; color: #666;">Correctly detected PII</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card metric-tn" style="text-align: center; padding: 0.5rem;">
            <h4 style="margin: 0; color: #17a2b8; font-size: 0.9rem;">True Negatives</h4>
            <h3 style="margin: 0.3rem 0; color: #17a2b8; font-size: 1.5rem;">{metrics_data['tn']}</h3>
            <p style="margin: 0; font-size: 0.7rem; color: #666;">Correctly ignored non-PII</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card metric-fp" style="text-align: center; padding: 0.5rem;">
            <h4 style="margin: 0; color: #ff7f0e; font-size: 0.9rem;">False Positives</h4>
            <h3 style="margin: 0.3rem 0; color: #ff7f0e; font-size: 1.5rem;">{metrics_data['fp']}</h3>
            <p style="margin: 0; font-size: 0.7rem; color: #666;">Incorrectly flagged non-PII</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card metric-fn" style="text-align: center; padding: 0.5rem;">
            <h4 style="margin: 0; color: #d62728; font-size: 0.9rem;">False Negatives</h4>
            <h3 style="margin: 0.3rem 0; color: #d62728; font-size: 1.5rem;">{metrics_data['fn']}</h3>
            <p style="margin: 0; font-size: 0.7rem; color: #666;">Missed PII</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Show performance metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Overall Accuracy", f"{metrics_data['accuracy']}%")
    with col2:
        st.metric("Precision", f"{metrics_data['precision']}%")
    with col3:
        st.metric("Recall", f"{metrics_data['recall']}%")
    with col4:
        st.metric("F1-Score", f"{metrics_data['f1_score']}%")


def _show_download_options(deidentified_data, metrics, pii_summary, session_manager, file_manager):
    """Show download options for processed data"""
    st.markdown("### Download Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Generate & Download CSV", use_container_width=True):
            with st.spinner("Generating CSV file..."):
                filepath = file_manager.save_processed_file(
                    deidentified_data, 
                    session_manager.get_current_user()
                )
                
                if filepath:
                    save_deidentified_data(
                        session_manager.get_current_user(), 
                        f"Deidentified_Data_{session_manager.get_current_user()}.csv",
                        filepath
                    )
                    
                    st.success("De-identified CSV generated successfully!")
                    with open(filepath, "rb") as f:
                        st.download_button(
                            "Download De-identified CSV", 
                            f, 
                            file_name="Deidentified_Data.csv", 
                            mime="text/csv", 
                            use_container_width=True
                        )
    
    with col2:
        if st.button("Generate & Download Report", use_container_width=True):
            with st.spinner("Generating accuracy report..."):
                try:
                    pdf_generator = PDFGenerator()
                    report_path = pdf_generator.generate_accuracy_report(
                        metrics.compute_accuracy_metrics(),
                        pii_summary,
                        session_manager.get_current_user()
                    )
                    
                    if report_path:
                        st.success("Accuracy report generated successfully!")
                        with open(report_path, "rb") as f:
                            st.download_button(
                                "Download Accuracy Report", 
                                f, 
                                file_name="Accuracy_Report.pdf", 
                                mime="application/pdf", 
                                use_container_width=True
                            )
                except Exception as e:
                    st.error(f"Error generating report: {str(e)}")


def _show_pii_summary(pii_summary):
    """Show PII detection summary with visualizations"""
    st.markdown("### PII Detection Summary")
    
    total_detections = sum(pii_summary.values())
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total PII Detections", format_number(total_detections))
    with col2:
        st.metric("Columns with PII", len(pii_summary))
    with col3:
        avg_detections = total_detections / len(pii_summary) if pii_summary else 0
        st.metric("Avg per Column", f"{avg_detections:.1f}")
    
    # Show detailed breakdown
    summary_df = pd.DataFrame.from_dict(pii_summary, orient='index', columns=['Count'])
    summary_df = summary_df.sort_values('Count', ascending=False)
    st.dataframe(summary_df, use_container_width=True)
    
    # Visualization
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe']
        bars = ax.bar(summary_df.index, summary_df['Count'], color=colors[:len(summary_df)])
        ax.set_title("PII Detections by Column", fontsize=14, fontweight='bold')
        ax.set_ylabel("Count", fontsize=12)
        ax.set_xlabel("Columns", fontsize=12)
        plt.xticks(rotation=45, ha='right')
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
    
    with col2:
        fig2, ax2 = plt.subplots(figsize=(8, 6))
        colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe']
        wedges, texts, autotexts = ax2.pie(
            summary_df['Count'], 
            labels=summary_df.index, 
            autopct='%1.1f%%', 
            colors=colors[:len(summary_df)], 
            startangle=90
        )
        ax2.set_title("PII Distribution by Column", fontsize=14, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig2, use_container_width=True)
