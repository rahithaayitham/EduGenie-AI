"""
EduGenie AI - User Registration Controller
Handles input validation, email formatting, password strength checks, and user creation.
"""

import re
from typing import Tuple, Optional, Dict, Any
from authentication.password import generate_salt, hash_password
from database.database import create_user, get_user_by_email

EMAIL_REGEX = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")

def validate_registration_input(name: str, email: str, password: str, confirm_password: str) -> Tuple[bool, str]:
    """Validates registration form inputs."""
    if not name or len(name.strip()) < 2:
        return False, "Please enter your full name (minimum 2 characters)."

    email_clean = email.strip().lower()
    if not email_clean or not EMAIL_REGEX.match(email_clean):
        return False, "Please provide a valid email address."

    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."

    if password != confirm_password:
        return False, "Passwords do not match. Please re-enter."

    # Check if user already exists
    existing_user = get_user_by_email(email_clean)
    if existing_user:
        return False, "An account with this email address already exists. Please log in."

    return True, ""

def register_user(name: str, email: str, password: str, confirm_password: str,
                  skill_level: str = "Beginner", preferred_language: str = "English") -> Tuple[bool, str, Optional[int]]:
    """Registers a new student account."""
    is_valid, error_msg = validate_registration_input(name, email, password, confirm_password)
    if not is_valid:
        return False, error_msg, None

    salt = generate_salt()
    pwd_hash = hash_password(password, salt)

    user_id = create_user(
        name=name.strip(),
        email=email.strip().lower(),
        password_hash=pwd_hash,
        salt=salt,
        skill_level=skill_level,
        preferred_language=preferred_language
    )

    if user_id is None:
        return False, "Failed to create account. An account with this email may already exist.", None

    return True, "Account created successfully! You can now log in.", user_id
