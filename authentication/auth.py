"""
EduGenie AI - Session State & Authentication Manager
Manages Streamlit session state, login gates, current user context, and logout routines.
"""

import streamlit as st
from typing import Optional, Dict, Any
from database.database import get_user_by_id

def init_auth_session() -> None:
    """Initializes authentication keys in st.session_state if not present."""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user" not in st.session_state:
        st.session_state.user = None
    if "user_id" not in st.session_state:
        st.session_state.user_id = None

def set_logged_in_user(user: Dict[str, Any]) -> None:
    """Sets the authenticated user into session state."""
    st.session_state.authenticated = True
    st.session_state.user = user
    st.session_state.user_id = user["id"]

def refresh_current_user() -> Optional[Dict[str, Any]]:
    """Refreshes the user dict from the database to keep session state current."""
    if is_authenticated() and st.session_state.user_id:
        user = get_user_by_id(st.session_state.user_id)
        if user:
            safe_user = {k: v for k, v in user.items() if k not in ("password_hash", "salt")}
            st.session_state.user = safe_user
            return safe_user
    return None

def is_authenticated() -> bool:
    """Checks whether the current session is authenticated."""
    return st.session_state.get("authenticated", False) and st.session_state.get("user") is not None

def get_current_user() -> Optional[Dict[str, Any]]:
    """Returns the current logged-in user dictionary."""
    if is_authenticated():
        return st.session_state.get("user")
    return None

def get_current_user_id() -> Optional[int]:
    """Returns the current user ID."""
    if is_authenticated():
        return st.session_state.get("user_id")
    return None

def logout_user() -> None:
    """Logs out the user and clears all user-specific session state."""
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.user_id = None
    # Clear feature session caches
    for key in list(st.session_state.keys()):
        if key.startswith("cached_") or key.startswith("quiz_") or key.startswith("active_"):
            del st.session_state[key]

def require_auth() -> bool:
    """
    Renders an authentication gate on pages that require login.
    Returns True if user is logged in, False otherwise (and renders warning + login button).
    """
    init_auth_session()
    if not is_authenticated():
        st.warning("⚠️ **Access Restricted**: Please log in or register to access this feature.")
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("🔑 Go to Login", type="primary", use_container_width=True):
                st.switch_page("pages/1_Login_Register.py")
        st.stop()
        return False
    return True
