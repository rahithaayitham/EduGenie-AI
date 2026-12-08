"""
EduGenie AI - System Settings & API Configuration
"""

import os
import streamlit as st
from pathlib import Path
from config.config import APP_NAME, BASE_DIR, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import get_user_settings, update_user_settings
from ai.gemini_service import gemini_service

st.set_page_config(
    page_title=f"Settings - {APP_NAME}",
    page_icon="⚙️",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]
user_settings = get_user_settings(user_id)

render_hero_banner(
    title="Application Settings & AI Integration",
    subtitle="Configure platform appearance, academic preferences, and Gemini API integration credentials.",
    icon="⚙️"
)

tab_preferences, tab_ai_config, tab_about = st.tabs(["🎨 Preferences & Study Options", "🔑 Gemini AI Configuration", "ℹ️ System Info"])

with tab_preferences:
    st.markdown("### User Interface & Study Options")
    with st.form("settings_form"):
        col1, col2 = st.columns(2)
        with col1:
            theme_choice = st.selectbox("Application Theme", options=["Dark", "Light"], index=0 if user_settings.get("theme") == "Dark" else 1)
            lang_idx = SUPPORTED_LANGUAGES.index(user_settings.get("language", "English")) if user_settings.get("language") in SUPPORTED_LANGUAGES else 0
            study_lang = st.selectbox("Default Study Language", options=SUPPORTED_LANGUAGES, index=lang_idx)

        with col2:
            notif = st.checkbox("Enable Daily Streak & Task Reminders", value=bool(user_settings.get("notifications_enabled", 1)))
            detailed = st.checkbox("Default to Detailed Explanations in AI Tutor", value=bool(user_settings.get("detailed_explanations", 0)))

        submit_settings = st.form_submit_button("💾 Save Preferences", type="primary")
        if submit_settings:
            update_user_settings(
                user_id=user_id,
                theme=theme_choice,
                language=study_lang,
                notifications_enabled=1 if notif else 0,
                detailed_explanations=1 if detailed else 0
            )
            st.success("✅ Preferences saved successfully!")
            st.rerun()

with tab_ai_config:
    st.markdown("### Gemini AI Integration")
    st.markdown("""
    EduGenie AI utilizes Google's Gemini models through the Google GenAI SDK.
    All modules (Chatbot, Summarizer, Flashcards, Roadmap, Quizzes, Recommendations) share a single centralized client to conserve API quotas.
    """)

    current_env_key = os.getenv("GEMINI_API_KEY", "")
    masked_key = (current_env_key[:6] + "..." + current_env_key[-4:]) if len(current_env_key) > 10 else ("Not Set" if not current_env_key else "••••••••")

    st.markdown(f"**Current Status:** {'🟢 Configured' if gemini_service.is_available() else '🟡 Offline / Algorithmic Engine Active'}")
    st.markdown(f"**Active Key:** `{masked_key}`")

    with st.form("gemini_key_form"):
        new_api_key = st.text_input(
            "Enter Gemini API Key (GEMINI_API_KEY):",
            type="password",
            placeholder="AIzaSy..."
        )
        submit_key = st.form_submit_button("🔑 Update API Key", type="primary")

        if submit_key:
            if not new_api_key.strip():
                st.error("Please enter a valid API key.")
            else:
                clean_key = new_api_key.strip()
                os.environ["GEMINI_API_KEY"] = clean_key
                # Update .env file
                env_file = BASE_DIR / ".env"
                env_lines = []
                if env_file.exists():
                    with open(env_file, "r", encoding="utf-8") as f:
                        for line in f:
                            if line.startswith("GEMINI_API_KEY="):
                                continue
                            env_lines.append(line.rstrip())
                env_lines.append(f"GEMINI_API_KEY={clean_key}")
                with open(env_file, "w", encoding="utf-8") as f:
                    f.write("\n".join(env_lines) + "\n")

                gemini_service._init_client()
                st.success("✅ GEMINI_API_KEY updated and client refreshed!")
                st.rerun()

    st.markdown("---")
    st.markdown("#### Test Live AI Connection")
    if st.button("🧪 Run Diagnostic Test Request"):
        if not gemini_service.is_available():
            st.error("❌ Gemini API key is not configured. Please input your key above.")
        else:
            with st.spinner("Sending test ping to Gemini API..."):
                try:
                    resp = gemini_service.generate_text("Explain what AI is in one sentence.")
                    st.success(f"✅ Connection Successful! Gemini response:\n\n> {resp}")
                except Exception as e:
                    st.error(f"❌ Connection Failed: {str(e)}")

with tab_about:
    st.markdown("### System Architecture & Health")
    st.markdown(f"""
    - **Platform:** {APP_NAME} v1.0.0
    - **Database:** SQLite (WAL Mode, Thread-Safe)
    - **Document Parsing:** PDF (pypdf), Word (python-docx), PowerPoint (python-pptx)
    - **Visualization:** Plotly Interactive Graph Engine
    - **Data Isolation:** User ID multi-tenant isolation active
    """)
