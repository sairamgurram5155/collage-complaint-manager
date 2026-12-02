"""Centralized defensive validation and sanitization."""
import re
from datetime import date, datetime
from .constants import CATEGORIES, PRIORITIES, STATUSES

ROLL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9/_-]{2,24}$")
ID_RE = re.compile(r"^CMP-\d{6}$")

def clean_text(value, field, minimum=1, maximum=120):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be text.")
    value = " ".join(value.strip().split())
    if len(value) < minimum:
        raise ValueError(f"{field} must contain at least {minimum} character(s).")
    if len(value) > maximum:
        raise ValueError(f"{field} must not exceed {maximum} characters.")
    if any(ord(ch) < 32 and ch not in "\t" for ch in value):
        raise ValueError(f"{field} contains unsupported control characters.")
    return value

def validate_roll(value):
    value = clean_text(value, "Roll number", 3, 25).upper()
    if not ROLL_RE.fullmatch(value):
        raise ValueError("Roll number may contain letters, numbers, /, _ or - only.")
    return value

def validate_choice(value, choices, field):
    value = clean_text(value, field, 1, 40)
    for choice in choices:
        if value.casefold() == choice.casefold():
            return choice
    raise ValueError(f"{field} must be one of: {', '.join(choices)}.")

def validate_date(value, field="Date"):
    value = clean_text(value, field, 10, 10)
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field} must use YYYY-MM-DD format.") from exc
    return parsed.isoformat()

def validate_new_complaint(data):
    required = {
        "student_name": (2, 80), "department": (2, 60),
        "description": (10, 1000)
    }
    result = {}
    for key, (lo, hi) in required.items():
        result[key] = clean_text(data.get(key, ""), key.replace("_", " ").title(), lo, hi)
    result["roll_number"] = validate_roll(data.get("roll_number", ""))
    result["category"] = validate_choice(data.get("category", ""), CATEGORIES, "Category")
    result["priority"] = validate_choice(data.get("priority", "Medium"), PRIORITIES, "Priority")
    result["deadline"] = validate_date(data.get("deadline", ""), "Deadline")
    return result

def validate_status(value):
    return validate_choice(value, STATUSES, "Status")
