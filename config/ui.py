"""
EduGenie AI - UI Components & Layout Utilities
Provides consistent styling, headers, sidebars, and navigation across all Streamlit pages.
"""

import streamlit as st
from pathlib import Path
from config.config import APP_NAME, APP_SUBTITLE, ASSETS_DIR
from authentication.auth import is_authenticated, get_current_user, logout_user, refresh_current_user
from database.database import get_gamification

def apply_custom_styles() -> None:
    """Injects the global CSS design system into the Streamlit app."""
    css_file = ASSETS_DIR / "styles.css"
    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def render_hero_banner(title: str, subtitle: str, icon: str = "✨") -> None:
    """Renders a modern gradient banner at the top of pages."""
    st.markdown(f"""
    <div class="eg-hero-header">
        <div class="eg-hero-title">{icon} {title}</div>
        <p class="eg-hero-subtitle">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar_brand() -> None:
    """Renders the EduGenie brand header, student status, and quick logout in the sidebar."""
    logo_path = ASSETS_DIR / "logo.png"
    if logo_path.exists():
        st.sidebar.image(str(logo_path), width=160)
    else:
        st.sidebar.markdown(f"## 🧞 {APP_NAME}")

    st.sidebar.markdown(f"<div style='font-size:12px; color:#94A3B8; margin-top:-10px; margin-bottom:15px;'>{APP_SUBTITLE}</div>", unsafe_allow_html=True)

    if is_authenticated():
        user = refresh_current_user() or get_current_user()
        if user:
            gamification = get_gamification(user["id"])
            st.sidebar.markdown("---")
            st.sidebar.markdown(f"👤 **{user.get('name', 'Student')}**")
            st.sidebar.markdown(f"<span class='eg-chip eg-chip-primary'>Level {gamification.get('level', 1)}</span> <span class='eg-chip eg-chip-success'>{gamification.get('total_xp', 0):,} XP</span> <span class='eg-chip eg-chip-warning'>🔥 {gamification.get('streak_days', 1)}d</span>", unsafe_allow_html=True)
            if user.get("current_course"):
                st.sidebar.markdown(f"<div style='font-size:11px; color:#94A3B8; margin-top:6px;'>📚 {user['current_course']}</div>", unsafe_allow_html=True)

            st.sidebar.markdown("---")
            if st.sidebar.button("🚪 Log Out", use_container_width=True):
                logout_user()
                st.rerun()
    else:
        st.sidebar.markdown("---")
        st.sidebar.info("💡 You are currently browsing as a guest. Please log in to save your learning progress.")
