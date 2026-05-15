"""
backend/guardrails/privacy.py — PII Redaction & Compliance Layer.
Ensures responses align with GDPR, HIPAA, and DPDP Act by redacting sensitive information.
"""
import re
import logging

logger = logging.getLogger(__name__)

# Regular expressions for common PII patterns
PII_PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "IP_ADDRESS": r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
    "PHONE": r"\b\d{3}[-.\s]??\d{3}[-.\s]??\d{4}\b",
    "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "SECRET_KEY": r"(?i)(api[_-]?key|secret|password|token)['\"]?\s*[:=]\s*['\"]?([a-zA-Z0-9_\-\.]{16,})['\"]?"
}

def redact_pii(text: str) -> str:
    """
    Identifies and redacts PII from the provided text to ensure enterprise compliance.
    Replaces sensitive data with [REDACTED <TYPE>].
    """
    if not text:
        return text

    redacted_text = text
    
    for label, pattern in PII_PATTERNS.items():
        try:
            # For Secret Keys, we want to keep the key name but hide the value
            if label == "SECRET_KEY":
                redacted_text = re.sub(pattern, r"\1: [REDACTED SECRET]", redacted_text)
            else:
                redacted_text = re.sub(pattern, f"[REDACTED {label}]", redacted_text)
        except Exception as e:
            logger.error(f"Redaction error for {label}: {e}")
            
    if redacted_text != text:
        logger.info("🔒 Privacy Guardrail: PII detected and redacted from response.")
        
    return redacted_text

def scan_for_privacy_violations(text: str) -> list[str]:
    """Returns a list of PII types found in the text without redacting them."""
    found = []
    for label, pattern in PII_PATTERNS.items():
        if re.search(pattern, text):
            found.append(label)
    return found
