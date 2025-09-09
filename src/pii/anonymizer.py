"""
PII Anonymization Module

Contains functions for anonymizing detected PII using various methods.
"""

import re
import random
import string
from typing import Dict, Any
from config.patterns import PII_TYPE_MAPPING


class PIIAnonymizer:
    """Main class for PII anonymization operations"""
    
    def __init__(self):
        self.pseudo_counters = {pii_type: 1 for pii_type in PII_TYPE_MAPPING.values()}
        self.pseudo_maps = {pii_type: {} for pii_type in PII_TYPE_MAPPING.values()}
        self.type_mapping = PII_TYPE_MAPPING
    
    def mask_pii(self, pii_type: str, value: str) -> str:
        """Mask PII using standard masking rules"""
        mapped_type = self.type_mapping.get(pii_type, pii_type.lower())
        
        if mapped_type == "aadhaar":
            return self._mask_aadhaar(value)
        elif mapped_type == "pan":
            return self._mask_pan(value)
        elif mapped_type == "credit_card":
            return self._mask_credit_card(value)
        elif mapped_type == "email":
            return self._mask_email(value)
        elif mapped_type == "phone":
            return self._mask_phone(value)
        else:
            return value
    
    def anonymize_pii(self, pii_type: str, value: str) -> str:
        """Full anonymization for sensitive data"""
        mapped_type = self.type_mapping.get(pii_type, pii_type.lower())
        
        if mapped_type == "credit_card":
            return self._random_string(16)
        elif mapped_type == "email":
            return f"{self._random_string(8)}@{self._random_string(5)}.com"
        elif mapped_type == "aadhaar":
            return self._random_string(12)
        elif mapped_type == "pan":
            return self._random_string(5).upper() + self._random_string(4) + self._random_string(1).upper()
        elif mapped_type == "phone":
            return "9" + self._random_string(9)
        else:
            return self._random_string(10)
    
    def pseudo_anonymize_pii(self, pii_type: str, value: str) -> str:
        """Pseudo-anonymization (fake but realistic values)"""
        mapped_type = self.type_mapping.get(pii_type, pii_type.lower())
        
        # Custom pseudo-anonymization for email
        if mapped_type == "email":
            try:
                _, domain = value.strip().split("@")
            except Exception:
                domain = "gmail.com"
            
            if value not in self.pseudo_maps["email"]:
                self.pseudo_maps["email"][value] = f"user{self.pseudo_counters['email']}@{domain}"
                self.pseudo_counters["email"] += 1
            return self.pseudo_maps["email"][value]
        else:
            return self._pseudo_anonymize(value, mapped_type)
    
    def selective_deidentify(self, pii_type: str, value: str) -> str:
        """Selective de-identification with field-specific rules"""
        if not hasattr(self, 'email_map'):
            self.email_map = {}
        if not hasattr(self, 'email_counter'):
            self.email_counter = 1

        if pii_type.lower() == "credit_card":
            digits = re.sub(r'\D', '', value)
            if len(digits) < 13:
                return value
            return f"XXXX-XXXX-XXXX-{digits[-4:]}"
        elif pii_type.lower() == "email":
            try:
                _, domain = value.strip().split("@")
            except Exception:
                domain = "gmail.com"
            
            if value not in self.email_map:
                pseudo_email = f"email{self.email_counter}@{domain}"
                self.email_map[value] = pseudo_email
                self.email_counter += 1
            return self.email_map[value]
        elif pii_type.lower() == "aadhaar":
            digits = re.sub(r'\D', '', value)
            if len(digits) == 12:
                return digits[:4] + "XXXX" + digits[8:]
            return value
        elif pii_type.lower() == "pan":
            return ''.join(random.choices(string.ascii_uppercase, k=5)) + \
                   ''.join(random.choices(string.digits, k=4)) + \
                   random.choice(string.ascii_uppercase)
        else:
            return value
    
    def mask_dataframe(self, df):
        """Mask all PII in a DataFrame"""
        from .detector import PIIDetector
        detector = PIIDetector()
        
        masked_df = df.copy()
        for col in masked_df.columns:
            masked_df[col] = masked_df[col].apply(lambda x: self._mask_cell(str(x), detector))
        return masked_df
    
    def _mask_cell(self, cell: str, detector) -> str:
        """Mask PII in a single cell"""
        detections = detector.detect_pii(cell)
        if not detections:
            return cell
        
        result = cell
        for pii_type, match in detections:
            masked_value = self.mask_pii(pii_type, match)
            result = result.replace(match, masked_value)
        
        return result
    
    def _mask_aadhaar(self, aadhaar: str) -> str:
        """Mask Aadhaar number"""
        digits = re.sub(r"\D", "", aadhaar)
        if len(digits) == 12:
            return digits[:4] + "-XXXX-" + digits[-4:]
        return aadhaar
    
    def _mask_pan(self, pan: str) -> str:
        """Mask PAN number"""
        if len(pan) == 10:
            return pan[:5] + "****" + pan[-1:]
        return pan
    
    def _mask_credit_card(self, card_number: str) -> str:
        """Mask credit card number"""
        digits_only = re.sub(r'[^0-9]', '', card_number)
        if len(digits_only) < 13:
            return card_number
        return f"XXXX-XXXX-XXXX-{digits_only[-4:]}"
    
    def _mask_email(self, email: str) -> str:
        """Mask email address"""
        try:
            local, domain = email.split("@", 1)
            if not local:
                return email
            first_char = local[0]
            last_char = local[-1] if len(local) > 1 else ""
            masked_local = f"{first_char}****{last_char}"
            return masked_local + "@" + domain
        except:
            return email
    
    def _mask_phone(self, phone: str) -> str:
        """Mask phone number"""
        digits = re.sub(r'\D', '', phone)
        if len(digits) == 10:
            return "XXXXXX" + digits[-4:]
        return "XXXXXXXXXX"
    
    def _pseudo_anonymize(self, value: str, pii_type: str) -> str:
        """Generate pseudo-anonymous value"""
        if value not in self.pseudo_maps[pii_type]:
            self.pseudo_maps[pii_type][value] = f"{pii_type}_{self.pseudo_counters[pii_type]}"
            self.pseudo_counters[pii_type] += 1
        return self.pseudo_maps[pii_type][value]
    
    def _random_string(self, length: int) -> str:
        """Generate random string of specified length"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
