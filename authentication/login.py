"""
EduGenie AI - User Login Controller
Handles secure authentication verification, streak updates, and user session retrieval.
"""

from typing import Tuple, Optional, Dict, Any
from authentication.password import verify_password
from database.database import get_user_by_email, update_learning_streak, award_xp
from config.config import XP_RULES

def authenticate_user(email: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Authenticates user credentials.
    Returns (success, message, user_dict).
    Does not reveal whether email or password was wrong to prevent enumeration attacks.
    """
    if not email or not password:
        return False, "Please enter both email and password.", None

    user = get_user_by_email(email.strip().lower())
    if not user:
        return False, "Invalid email or password combination.", None

    stored_hash = user.get("password_hash", "")
    salt = user.get("salt", "")

    if not verify_password(password, stored_hash, salt):
        return False, "Invalid email or password combination.", None

    # Update learning streak on successful login
    update_learning_streak(user["id"])
    award_xp(user["id"], XP_RULES["login_daily"])

    # Clean user dict (strip sensitive salt and hash)
    safe_user = {k: v for k, v in user.items() if k not in ("password_hash", "salt")}
    return True, "Login successful!", safe_user
