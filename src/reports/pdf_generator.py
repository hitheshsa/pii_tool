"""
PDF Report Generator Module

Handles generation of PDF reports for PII detection and accuracy analysis.
"""

import time
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from config.settings import REPORTS_FOLDER
from src.utils.helpers import ensure_directory_exists, generate_filename
from src.utils.database import get_ist_time


class PDFGenerator:
    """Main class for PDF report generation"""
    
    def __init__(self):
        self.reports_folder = REPORTS_FOLDER
        ensure_directory_exists(self.reports_folder)
        self.styles = getSampleStyleSheet()
    
    def generate_accuracy_report(self, metrics_data: dict, pii_summary: dict, username: str) -> str:
        """Generate comprehensive accuracy report PDF"""
        try:
            # Create filename
            filename = generate_filename("Accuracy_Report", username, "pdf")
            filepath = f"{self.reports_folder}/{filename}"
            
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            elements = []
            
            # Add content
            self._add_report_header(elements)
            self._add_metadata(elements, username)
            self._add_executive_summary(elements, metrics_data)
            self._add_key_metrics(elements, metrics_data)
            self._add_confusion_matrix(elements, metrics_data)
            self._add_pii_summary(elements, pii_summary)
            self._add_performance_analysis(elements, metrics_data)
            self._add_recommendations(elements, metrics_data)
            self._add_footer(elements)
            
            # Build PDF
            doc.build(elements)
            return filepath
            
        except Exception as e:
            print(f"Error generating PDF report: {e}")
            return None
    
    def _add_report_header(self, elements):
        """Add report header"""
        elements.append(Paragraph("PII Detection Accuracy Report", self.styles["Title"]))
        elements.append(Spacer(1, 12))
    
    def _add_metadata(self, elements, username):
        """Add report metadata"""
        elements.append(Paragraph(f"Generated for: {username}", self.styles["Normal"]))
        elements.append(Paragraph(f"Generated on: {get_ist_time()}", self.styles["Normal"]))
        elements.append(Paragraph("Report Type: Accuracy Analysis", self.styles["Normal"]))
        elements.append(Spacer(1, 20))
    
    def _add_executive_summary(self, elements, metrics_data):
        """Add executive summary"""
        elements.append(Paragraph("Executive Summary", self.styles["Heading2"]))
        
        total_samples = metrics_data.get('total_samples', 0)
        accuracy = metrics_data.get('accuracy', 0)
        
        summary_text = (
            f"This report provides a comprehensive analysis of PII detection accuracy "
            f"for the processed dataset. The system analyzed {total_samples:,} data points "
            f"and achieved an overall accuracy of {accuracy}%."
        )
        
        elements.append(Paragraph(summary_text, self.styles["Normal"]))
        elements.append(Spacer(1, 12))
    
    def _add_key_metrics(self, elements, metrics_data):
        """Add key performance metrics table"""
        elements.append(Paragraph("Key Performance Metrics", self.styles["Heading2"]))
        
        metrics_table_data = [
            ['Metric', 'Value', 'Description'],
            ['Overall Accuracy', f"{metrics_data.get('accuracy', 0)}%", 'Percentage of correct predictions'],
            ['Precision', f"{metrics_data.get('precision', 0)}%", 'True positive rate'],
            ['Recall (Sensitivity)', f"{metrics_data.get('recall', 0)}%", 'Detection rate for actual PII'],
            ['Specificity', f"{metrics_data.get('specificity', 0)}%", 'True negative rate'],
            ['F1-Score', f"{metrics_data.get('f1_score', 0)}%", 'Balanced measure of precision and recall'],
            ['Error Rate', f"{metrics_data.get('error_rate', 0)}%", 'Percentage of incorrect predictions'],
            ['Total Samples', f"{metrics_data.get('total_samples', 0):,}", 'Total data points analyzed']
        ]
        
        metrics_table = Table(metrics_table_data, colWidths=[2.5*inch, 1.5*inch, 3*inch])
        metrics_table.setStyle(self._get_table_style())
        
        elements.append(metrics_table)
        elements.append(Spacer(1, 20))
    
    def _add_confusion_matrix(self, elements, metrics_data):
        """Add confusion matrix"""
        elements.append(Paragraph("Confusion Matrix Analysis", self.styles["Heading2"]))
        
        confusion_data = [
            ['', 'Predicted PII', 'Predicted Non-PII'],
            ['Actual PII', str(metrics_data.get('tp', 0)), str(metrics_data.get('fn', 0))],
            ['Actual Non-PII', str(metrics_data.get('fp', 0)), str(metrics_data.get('tn', 0))]
        ]
        
        confusion_table = Table(confusion_data, colWidths=[2*inch, 2*inch, 2*inch])
        confusion_table.setStyle(self._get_table_style())
        
        elements.append(confusion_table)
        elements.append(Spacer(1, 12))
        
        # Add explanation
        elements.append(Paragraph("Confusion Matrix Legend:", self.styles["Heading3"]))
        elements.append(Paragraph(f"• True Positives (TP): {metrics_data.get('tp', 0)} - Correctly identified PII instances", self.styles["Normal"]))
        elements.append(Paragraph(f"• True Negatives (TN): {metrics_data.get('tn', 0)} - Correctly identified non-PII instances", self.styles["Normal"]))
        elements.append(Paragraph(f"• False Positives (FP): {metrics_data.get('fp', 0)} - Incorrectly flagged non-PII as PII", self.styles["Normal"]))
        elements.append(Paragraph(f"• False Negatives (FN): {metrics_data.get('fn', 0)} - Missed actual PII instances", self.styles["Normal"]))
        elements.append(Spacer(1, 20))
    
    def _add_pii_summary(self, elements, pii_summary):
        """Add PII detection summary"""
        if not pii_summary:
            return
        
        elements.append(Paragraph("PII Detection Summary", self.styles["Heading2"]))
        
        total_detections = sum(pii_summary.values())
        elements.append(Paragraph(f"Total PII instances detected: {total_detections}", self.styles["Normal"]))
        elements.append(Paragraph(f"Columns containing PII: {len(pii_summary)}", self.styles["Normal"]))
        elements.append(Spacer(1, 12))
        
        # PII detection by column table
        elements.append(Paragraph("PII Detections by Column", self.styles["Heading3"]))
        
        pii_data = [['Column', 'PII Count']]
        for column, count in sorted(pii_summary.items(), key=lambda x: x[1], reverse=True):
            pii_data.append([column, str(count)])
        
        pii_table = Table(pii_data, colWidths=[4*inch, 2*inch])
        pii_table.setStyle(self._get_table_style())
        
        elements.append(pii_table)
        elements.append(Spacer(1, 20))
    
    def _add_performance_analysis(self, elements, metrics_data):
        """Add performance analysis"""
        elements.append(Paragraph("Performance Analysis", self.styles["Heading2"]))
        
        accuracy = metrics_data.get('accuracy', 0)
        
        if accuracy >= 95:
            performance_text = "Excellent Performance: The PII detection system is performing exceptionally well with high accuracy across all metrics."
        elif accuracy >= 90:
            performance_text = "Very Good Performance: The system is performing well with high accuracy and reliable detection."
        elif accuracy >= 85:
            performance_text = "Good Performance: The system is performing adequately with room for minor improvements."
        elif accuracy >= 80:
            performance_text = "Satisfactory Performance: The system meets basic requirements but could benefit from optimization."
        else:
            performance_text = "Needs Improvement: The system requires optimization to improve detection accuracy."
        
        elements.append(Paragraph(performance_text, self.styles["Normal"]))
        elements.append(Spacer(1, 12))
    
    def _add_recommendations(self, elements, metrics_data):
        """Add recommendations"""
        elements.append(Paragraph("Recommendations", self.styles["Heading2"]))
        
        recommendations = []
        
        precision = metrics_data.get('precision', 0)
        recall = metrics_data.get('recall', 0)
        f1_score = metrics_data.get('f1_score', 0)
        total_samples = metrics_data.get('total_samples', 0)
        
        if precision < 80:
            recommendations.append("• Consider refining detection patterns to reduce false positives")
        
        if recall < 80:
            recommendations.append("• Improve detection patterns to catch more PII instances")
        
        if f1_score < 80:
            recommendations.append("• Balance precision and recall for optimal performance")
        
        if total_samples < 100:
            recommendations.append("• Test with larger datasets for more statistically significant results")
        
        if not recommendations:
            recommendations.append("• Continue monitoring performance with regular testing")
            recommendations.append("• Consider expanding to additional PII types if needed")
        
        for rec in recommendations:
            elements.append(Paragraph(rec, self.styles["Normal"]))
        
        elements.append(Spacer(1, 20))
    
    def _add_footer(self, elements):
        """Add report footer"""
        elements.append(Paragraph("Report Generated by PII De-Identification Tool", self.styles["Normal"]))
        elements.append(Paragraph(f"Generated on: {get_ist_time()}", self.styles["Normal"]))
    
    def _get_table_style(self):
        """Get standard table style"""
        return TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.1725, 0.2392, 0.3137)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), "LEFT"),
            ('FONTNAME', (0, 0), (-1, 0), "Helvetica-Bold"),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.Color(0.9255, 0.9412, 0.9451)),
            ('FONTNAME', (0, 1), (-1, -1), "Helvetica"),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.7412, 0.7647, 0.7804)),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ])
