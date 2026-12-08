"""
EduGenie AI - Student Profile & Account Management
"""

import streamlit as st
from config.config import APP_NAME, SKILL_LEVELS, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from authentication.password import verify_password, hash_password, generate_salt
from database.database import (
    update_user_profile, update_user_password, get_user_by_id,
    get_gamification, get_quiz_results, get_all_roadmaps
)

st.set_page_config(
    page_title=f"Student Profile - {APP_NAME}",
    page_icon="👤",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]
user_db = get_user_by_id(user_id)
gamification = get_gamification(user_id)

render_hero_banner(
    title="Student Profile & Settings",
    subtitle="Manage your learning preferences, academic level, and security credentials.",
    icon="👤"
)

tab_profile, tab_security, tab_stats = st.tabs(["📝 Academic Profile", "🔒 Security & Password", "📊 Account History"])

with tab_profile:
    st.markdown("### Personal & Learning Information")
    with st.form("profile_update_form"):
        col1, col2 = st.columns(2)
        with col1:
            name_val = st.text_input("Full Name", value=user_db.get("name", ""))
            email_val = st.text_input("Email Address (Read-only)", value=user_db.get("email", ""), disabled=True)
            current_course = st.text_input("Active Course", value=user_db.get("current_course", ""))

        with col2:
            skill_idx = SKILL_LEVELS.index(user_db.get("skill_level", "Beginner")) if user_db.get("skill_level") in SKILL_LEVELS else 0
            lang_idx = SUPPORTED_LANGUAGES.index(user_db.get("preferred_language", "English")) if user_db.get("preferred_language") in SUPPORTED_LANGUAGES else 0

            skill_val = st.selectbox("Current Skill Level", options=SKILL_LEVELS, index=skill_idx)
            lang_val = st.selectbox("Preferred Study Language", options=SUPPORTED_LANGUAGES, index=lang_idx)
            current_topic = st.text_input("Active Topic", value=user_db.get("current_topic", ""))

        submit_profile = st.form_submit_button("💾 Save Profile Changes", type="primary")
        if submit_profile:
            if not name_val.strip():
                st.error("Name cannot be empty.")
            else:
                update_user_profile(
                    user_id=user_id,
                    name=name_val,
                    skill_level=skill_val,
                    preferred_language=lang_val,
                    current_course=current_course,
                    current_topic=current_topic
                )
                refresh_current_user()
                st.success("✅ Profile updated successfully!")
                st.rerun()

with tab_security:
    st.markdown("### Update Password")
    with st.form("password_update_form"):
        curr_pwd = st.text_input("Current Password", type="password")
        new_pwd = st.text_input("New Password (Min 6 characters)", type="password")
        conf_new_pwd = st.text_input("Confirm New Password", type="password")

        submit_pwd = st.form_submit_button("🔑 Update Password", type="primary")
        if submit_pwd:
            if not curr_pwd or not new_pwd or not conf_new_pwd:
                st.error("Please fill in all password fields.")
            elif new_pwd != conf_new_pwd:
                st.error("New passwords do not match.")
            elif len(new_pwd) < 6:
                st.error("New password must be at least 6 characters.")
            else:
                # Verify current password
                stored_hash = user_db.get("password_hash", "")
                salt = user_db.get("salt", "")
                if not verify_password(curr_pwd, stored_hash, salt):
                    st.error("Current password is incorrect.")
                else:
                    new_salt = generate_salt()
                    new_hash = hash_password(new_pwd, new_salt)
                    update_user_password(user_id, new_hash, new_salt)
                    st.success("✅ Password updated successfully!")

with tab_stats:
    st.markdown("### Academic Lifetime Overview")
    roadmaps = get_all_roadmaps(user_id)
    quizzes = get_quiz_results(user_id)

    col_s1, col_s2, col_s3, col_s4 = st.columns(4)
    with col_s1:
        st.metric("Total Experience", f"{gamification.get('total_xp', 0):,} XP")
    with col_s2:
        st.metric("Active Streak", f"{gamification.get('streak_days', 1)} Days")
    with col_s3:
        st.metric("Roadmaps Created", len(roadmaps))
    with col_s4:
        st.metric("Quizzes Completed", len(quizzes))

    st.markdown(f"**Member Since:** {user_db.get('created_at', '')[:10]}")
    st.markdown(f"**Last Active:** {user_db.get('last_active', '')[:10]}")
