"""
PII Validation Module

Contains functions for validating detected PII to reduce false positives.
"""

import re
from typing import Dict, Any
from config.patterns import PAN_ENTITY_TYPES, VALID_PAN_ENTITY_TYPES


class PIIValidator:
    """Main class for PII validation operations"""
    
    def __init__(self):
        self.entity_types = PAN_ENTITY_TYPES
        self.valid_entity_types = VALID_PAN_ENTITY_TYPES
    
    def is_valid_pii(self, pii_type: str, value: str) -> bool:
        """Validate detected PII candidates using stricter semantics"""
        value = self._normalize_match_value(value)
        digits_only = re.sub(r"\D", "", value or "")
        
        if pii_type.lower() == "aadhaar":
            return (
                len(digits_only) == 12
                and digits_only[0] in "23456789"
                and self._verhoeff_check(digits_only)
            )
        elif pii_type.lower() == "pan":
            return self._validate_pan(value)
        elif pii_type.lower() == "credit_card":
            return 13 <= len(digits_only) <= 19 and self._luhn_check(value)
        elif pii_type.lower() == "email":
            return self._validate_email(value)
        elif pii_type.lower() == "phone":
            return bool(re.fullmatch(r"[6-9][0-9]{9}", digits_only))
        
        return False
    
    def any_true_pii(self, text: str) -> bool:
        """Check if text contains any VALID PII"""
        from .detector import PIIDetector
        detector = PIIDetector()
        
        if not text:
            return False
        
        for pii_type, match in detector.detect_pii(text):
            if self.is_valid_pii(pii_type, match):
                return True
        return False
    
    def _validate_pan(self, pan: str, surname: str = None) -> bool:
        """Comprehensive PAN validation"""
        if not pan or not isinstance(pan, str):
            return False
        
        pan = pan.strip().upper()
        
        if len(pan) != 10:
            return False
        
        if not re.match(r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$", pan):
            return False
        
        if pan[3] not in self.valid_entity_types:
            return False
        
        if pan[3] == 'P' and surname:
            if pan[4] != surname.strip().upper()[0]:
                return False
        
        # Additional business logic checks
        if pan[3] in 'CFHATBLBJG' and not pan[4].isalpha():
            return False
        
        return self._validate_pan_check_digit(pan)
    
    def _validate_pan_check_digit(self, pan: str) -> bool:
        """Validate PAN check digit using official algorithm"""
        if len(pan) != 10:
            return False
        
        first_nine = pan[:9]
        weights = [1, 3, 7, 1, 3, 7, 1, 3, 7]
        sum_total = 0
        
        for i, char in enumerate(first_nine):
            if char.isalpha():
                char_value = ord(char.upper()) - ord('A') + 10
            else:
                char_value = int(char)
            
            weighted_value = char_value * weights[i]
            
            if weighted_value > 9:
                weighted_value = (weighted_value // 10) + (weighted_value % 10)
            
            sum_total += weighted_value
        
        check_digit_value = (10 - (sum_total % 10)) % 10
        expected_check_digit = chr(ord('A') + check_digit_value)
        
        return pan[9] == expected_check_digit
    
    def _validate_email(self, email: str) -> bool:
        """Comprehensive email validation"""
        if not email or not isinstance(email, str):
            return False
        
        email = email.strip()
        
        if len(email) < 5 or len(email) > 254:
            return False
        
        if email.count('@') != 1:
            return False
        
        local_part, domain_part = email.split('@')
        
        if len(local_part) < 1 or len(local_part) > 64:
            return False
        
        if len(domain_part) < 1 or len(domain_part) > 253:
            return False
        
        if '..' in email:
            return False
        
        valid_local_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.!#$%&'*+/=?^_`{|}~-")
        if not all(c in valid_local_chars for c in local_part):
            return False
        
        valid_domain_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-")
        if not all(c in valid_domain_chars for c in domain_part):
            return False
        
        if '.' not in domain_part:
            return False
        
        if (domain_part.startswith('.') or domain_part.endswith('.') or 
            domain_part.startswith('-') or domain_part.endswith('-')):
            return False
        
        tld = domain_part.split('.')[-1]
        if len(tld) < 2:
            return False
        
        return True
    
    def _luhn_check(self, card_number: str) -> bool:
        """Validate credit card number using Luhn algorithm"""
        number = re.sub(r'[^0-9]', '', card_number)
        
        if not number.isdigit() or len(number) < 13:
            return False
        
        digits = [int(d) for d in number]
        for i in range(len(digits) - 2, -1, -2):
            digits[i] *= 2
            if digits[i] > 9:
                digits[i] -= 9
        
        return sum(digits) % 10 == 0
    
    def _verhoeff_check(self, number: str) -> bool:
        """Validate using Verhoeff algorithm (used by Aadhaar)"""
        if not number or not number.isdigit():
            return False
        
        d = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
            [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
            [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
            [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
            [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
            [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
            [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
            [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
            [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
        ]
        p = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
            [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
            [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
            [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
            [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
            [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
            [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
        ]

        checksum = 0
        for i, ch in enumerate(reversed(number)):
            checksum = d[checksum][p[(i % 8)][int(ch)]]
        return checksum == 0
    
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
