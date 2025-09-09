"""
PII Detection Metrics Module

Contains functions for calculating and analyzing PII detection accuracy.
"""

import math
from typing import Dict, List, Tuple, Any


class PIIMetrics:
    """Main class for PII detection metrics and accuracy analysis"""
    
    def __init__(self):
        self.metrics = {
            'TP': 0,  # True Positives
            'TN': 0,  # True Negatives
            'FP': 0,  # False Positives
            'FN': 0   # False Negatives
        }
        self.metric_data = {
            'TP': [],
            'TN': [],
            'FP': [],
            'FN': []
        }
    
    def reset_metrics(self):
        """Reset all metrics to zero"""
        self.metrics = {'TP': 0, 'TN': 0, 'FP': 0, 'FN': 0}
        self.metric_data = {'TP': [], 'TN': [], 'FP': [], 'FN': []}
    
    def update_metrics(self, metric_type: str, count: int = 1, data: Any = None):
        """Update specific metric count"""
        if metric_type in self.metrics:
            self.metrics[metric_type] += count
            if data is not None:
                self.metric_data[metric_type].append(data)
    
    def compute_accuracy_metrics(self) -> Dict[str, float]:
        """Compute comprehensive accuracy metrics"""
        total_samples = sum(self.metrics.values())
        
        if total_samples == 0:
            return {
                "accuracy": 0.0,
                "precision": 0.0,
                "recall": 0.0,
                "f1_score": 0.0,
                "specificity": 0.0,
                "error_rate": 0.0,
                "total_samples": 0
            }
        
        # Basic metrics
        tp, tn, fp, fn = self.metrics['TP'], self.metrics['TN'], self.metrics['FP'], self.metrics['FN']
        
        # Calculate metrics
        accuracy = (tp + tn) / total_samples
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
        error_rate = (fp + fn) / total_samples
        
        return {
            "accuracy": round(accuracy * 100, 2),
            "precision": round(precision * 100, 2),
            "recall": round(recall * 100, 2),
            "f1_score": round(f1_score * 100, 2),
            "specificity": round(specificity * 100, 2),
            "error_rate": round(error_rate * 100, 2),
            "total_samples": total_samples,
            "tp": tp,
            "tn": tn,
            "fp": fp,
            "fn": fn
        }
    
    def get_accuracy_grade(self, accuracy_score: float) -> str:
        """Convert accuracy score to letter grade"""
        if accuracy_score >= 95:
            return "A+ (Excellent)"
        elif accuracy_score >= 90:
            return "A (Very Good)"
        elif accuracy_score >= 85:
            return "B+ (Good)"
        elif accuracy_score >= 80:
            return "B (Satisfactory)"
        elif accuracy_score >= 75:
            return "C+ (Average)"
        elif accuracy_score >= 70:
            return "C (Below Average)"
        elif accuracy_score >= 60:
            return "D (Poor)"
        else:
            return "F (Fail)"
    
    def analyze_accuracy_trends(self, accuracy_data: Dict[str, Dict]) -> List[str]:
        """Analyze accuracy trends and provide insights"""
        insights = []
        
        if not accuracy_data:
            return ["No data available for analysis"]
        
        # Find best performing PII type
        best_pii = max(accuracy_data.items(), key=lambda x: x[1]["accuracy"])
        insights.append(f"Best performing PII type: {best_pii[0]} ({best_pii[1]['accuracy']}% accuracy)")
        
        # Find worst performing PII type
        worst_pii = min(accuracy_data.items(), key=lambda x: x[1]["accuracy"])
        insights.append(f"Needs improvement: {worst_pii[0]} ({worst_pii[1]['accuracy']}% accuracy)")
        
        # Check for high false positive rates
        high_fp = [k for k, v in accuracy_data.items() if v["fp"] > v["tp"]]
        if high_fp:
            insights.append(f"High false positive rate: {', '.join(high_fp)}")
        
        # Check for high false negative rates
        high_fn = [k for k, v in accuracy_data.items() if v["fn"] > v["tp"]]
        if high_fn:
            insights.append(f"High false negative rate: {', '.join(high_fn)}")
        
        return insights
    
    def generate_confusion_matrix(self) -> Dict[str, int]:
        """Generate confusion matrix data"""
        return {
            'true_positive': self.metrics['TP'],
            'true_negative': self.metrics['TN'],
            'false_positive': self.metrics['FP'],
            'false_negative': self.metrics['FN']
        }
    
    def get_performance_summary(self) -> str:
        """Get a text summary of performance"""
        metrics = self.compute_accuracy_metrics()
        accuracy = metrics['accuracy']
        
        if accuracy >= 95:
            return "Excellent Performance: The PII detection system is performing exceptionally well with high accuracy across all metrics."
        elif accuracy >= 90:
            return "Very Good Performance: The system is performing well with high accuracy and reliable detection."
        elif accuracy >= 85:
            return "Good Performance: The system is performing adequately with room for minor improvements."
        elif accuracy >= 80:
            return "Satisfactory Performance: The system meets basic requirements but could benefit from optimization."
        else:
            return "Needs Improvement: The system requires optimization to improve detection accuracy."
    
    def get_recommendations(self) -> List[str]:
        """Get recommendations based on current metrics"""
        metrics = self.compute_accuracy_metrics()
        recommendations = []
        
        if metrics['precision'] < 80:
            recommendations.append("• Consider refining detection patterns to reduce false positives")
        
        if metrics['recall'] < 80:
            recommendations.append("• Improve detection patterns to catch more PII instances")
        
        if metrics['f1_score'] < 80:
            recommendations.append("• Balance precision and recall for optimal performance")
        
        if metrics['total_samples'] < 100:
            recommendations.append("• Test with larger datasets for more statistically significant results")
        
        if not recommendations:
            recommendations.append("• Continue monitoring performance with regular testing")
            recommendations.append("• Consider expanding to additional PII types if needed")
        
        return recommendations
