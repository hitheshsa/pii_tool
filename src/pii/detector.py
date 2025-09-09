"""
PII Detection Module

Contains functions for detecting various types of PII in text data.
"""

import re
from typing import List, Tuple
from config.patterns import PII_PATTERNS, PII_TYPE_MAPPING


class PIIDetector:
    """Main class for PII detection operations"""
    
    def __init__(self):
        self.patterns = PII_PATTERNS
        self.type_mapping = PII_TYPE_MAPPING
    
    def detect_pii(self, text: str) -> List[Tuple[str, str]]:
        """Detect PII in text using the compiled patterns"""
        results = []
        safe_text = text or ""
        
        # Collect matches with spans for overlap resolution
        span_results = []  # (type, value, start, end)
        for pii_type, pattern in self.patterns.items():
            for match in pattern.finditer(safe_text):
                span_results.append((pii_type, match.group(0), match.start(), match.end()))

        if not span_results:
            return []

        # Never classify pure 12-digit sequences as credit cards
        span_results = [
            (t, v, s, e)
            for (t, v, s, e) in span_results
            if not (t == "credit_card" and len(re.sub(r"\D", "", v)) == 12)
        ]

        # Drop Aadhaar matches that are fully contained within any credit card match span
        credit_spans = [(s, e) for (t, _v, s, e) in span_results if t == "credit_card"]
        filtered_spans = []
        for (t, v, s, e) in span_results:
            if t == "aadhaar" and any(s >= cs and e <= ce for (cs, ce) in credit_spans):
                continue
            filtered_spans.append((t, v, s, e))

        # If exact same string was detected as both types, prefer the more specific one
        values_by_type = {}
        for (t, v, _s, _e) in filtered_spans:
            values_by_type.setdefault(v, set()).add(t)
        
        final_list = []
        for (t, v, _s, _e) in filtered_spans:
            types_for_v = values_by_type.get(v, set())
            if "credit_card" in types_for_v and "aadhaar" in types_for_v:
                if t == "aadhaar":
                    continue
            final_list.append((t, v))

        return final_list
    
    def detect_pii_in_dataframe(self, df) -> dict:
        """Detect PII in entire dataframe and return summary"""
        pii_summary = {}
        
        for col in df.columns:
            col_pii_count = 0
            for value in df[col].astype(str):
                detections = self.detect_pii(value)
                if detections:
                    col_pii_count += len(detections)
            
            if col_pii_count > 0:
                pii_summary[col] = col_pii_count
        
        return pii_summary
    
    def get_supported_pii_types(self) -> List[str]:
        """Get list of supported PII types"""
        return list(self.patterns.keys())
    
    def _normalize_match_value(self, raw_value) -> str:
        """Normalize regex match values to a string"""
        if raw_value is None:
            return ""
        if isinstance(raw_value, tuple):
            for part in raw_value:
                if isinstance(part, str) and part:
                    return part
            return "".join(str(p) for p in raw_value if p)
        return str(raw_value)
