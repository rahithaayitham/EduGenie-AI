"""
EduGenie AI - Authentication Portal (Login & Register)
"""

import streamlit as st
from config.config import APP_NAME, APP_SUBTITLE, SKILL_LEVELS, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import init_auth_session, is_authenticated, set_logged_in_user, logout_user
from authentication.login import authenticate_user
from authentication.register import register_user

st.set_page_config(
    page_title=f"Login & Register - {APP_NAME}",
    page_icon="🔑",
    layout="wide"
)

apply_custom_styles()
init_auth_session()
render_sidebar_brand()

render_hero_banner(
    title="Student Authentication Portal",
    subtitle="Sign in to your EduGenie account or create a new student profile to unlock personalized learning.",
    icon="🔐"
)

if is_authenticated():
    user = st.session_state.user
    st.success(f"🎉 You are already logged in as **{user['name']}** ({user['email']})!")
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("📊 Go to Dashboard", type="primary", use_container_width=True):
            st.switch_page("pages/2_Dashboard.py")
    with col2:
        if st.button("🚪 Log Out", use_container_width=True):
            logout_user()
            st.rerun()
    st.stop()

# Auth Tabs
tab_login, tab_register = st.tabs(["🔑 Sign In", "📝 Create Account"])

with tab_login:
    st.markdown("### Access Your Academic Hub")
    st.markdown("Enter your registered credentials to resume your study plans and track progress.")

    with st.form("login_form", clear_on_submit=False):
        login_email = st.text_input("📧 Email Address", placeholder="e.g., student@university.edu")
        login_password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
        submit_login = st.form_submit_button("🚀 Sign In to EduGenie", type="primary", use_container_width=True)

        if submit_login:
            if not login_email or not login_password:
                st.error("Please fill in both email and password fields.")
            else:
                success, message, user_data = authenticate_user(login_email, login_password)
                if success and user_data:
                    set_logged_in_user(user_data)
                    st.success(f"Welcome back, **{user_data['name']}**! Redirecting to your dashboard...")
                    st.rerun()
                else:
                    st.error(f"❌ {message}")

with tab_register:
    st.markdown("### Join EduGenie AI")
    st.markdown("Set up your personalized AI learning companion in seconds.")

    with st.form("register_form", clear_on_submit=False):
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            reg_name = st.text_input("👤 Full Name", placeholder="e.g., Alex Johnson")
            reg_email = st.text_input("📧 Email Address", placeholder="e.g., alex.johnson@edu.com")
        with col_r2:
            reg_password = st.text_input("🔒 Password", type="password", placeholder="Min 6 characters")
            reg_confirm_password = st.text_input("🔒 Confirm Password", type="password", placeholder="Re-enter password")

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            reg_skill = st.selectbox("🎯 Current Skill Level", options=SKILL_LEVELS, index=0)
        with col_p2:
            reg_lang = st.selectbox("🌐 Preferred Study Language", options=SUPPORTED_LANGUAGES, index=0)

        submit_register = st.form_submit_button("✨ Create Student Account", type="primary", use_container_width=True)

        if submit_register:
            success, message, user_id = register_user(
                name=reg_name,
                email=reg_email,
                password=reg_password,
                confirm_password=reg_confirm_password,
                skill_level=reg_skill,
                preferred_language=reg_lang
            )
            if success and user_id:
                # Automatically log in
                _, _, new_user = authenticate_user(reg_email, reg_password)
                if new_user:
                    set_logged_in_user(new_user)
                st.success(f"🎉 Account registered successfully! Welcome to EduGenie AI, **{reg_name}**.")
                st.rerun()
            else:
                st.error(f"❌ {message}")

