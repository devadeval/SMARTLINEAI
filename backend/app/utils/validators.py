"""
Request Validators — backend/app/utils/validators.py
"""

import re


def validate_email(email: str) -> bool:
    if not email or not isinstance(email, str):
        return False
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email.strip()))


def validate_phone(phone: str) -> bool:
    if not phone or not isinstance(phone, str):
        return False
    clean_phone = re.sub(r"[\s\-\+\(\)]", "", phone)
    return clean_phone.isdigit() and len(clean_phone) >= 10


def validate_required_fields(data: dict, required_fields: list) -> tuple[bool, str]:
    if not data:
        return False, "Request body cannot be empty."
    missing = [field for field in required_fields if field not in data or data[field] is None or str(data[field]).strip() == ""]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, ""
