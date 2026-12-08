"""
EduGenie AI - AI Educational Content Generator
"""

import streamlit as st
from config.config import APP_NAME, SKILL_LEVELS, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import get_latest_roadmap
from learning.content import generate_educational_content

st.set_page_config(
    page_title=f"AI Learning Content - {APP_NAME}",
    page_icon="📖",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="AI Concept Explainer & Master Class",
    subtitle="Generate comprehensive, student-friendly academic lessons with core intuition, examples, and practice tasks.",
    icon="📖"
)

latest_rm = get_latest_roadmap(user_id)
default_topic = user.get("current_topic") or (latest_rm["topic"] if latest_rm else "Convolutional Neural Networks")

st.markdown("### Generate Deep-Dive Lesson")

with st.form("content_gen_form"):
    col1, col2 = st.columns(2)
    with col1:
        target_topic = st.text_input("Academic Topic / Unit", value=default_topic)
        skill_idx = SKILL_LEVELS.index(user.get("skill_level", "Beginner")) if user.get("skill_level") in SKILL_LEVELS else 0
        target_skill = st.selectbox("Target Skill Level", options=SKILL_LEVELS, index=skill_idx)
    with col2:
        lang_idx = SUPPORTED_LANGUAGES.index(user.get("preferred_language", "English")) if user.get("preferred_language") in SUPPORTED_LANGUAGES else 0
        target_lang = st.selectbox("Lesson Language", options=SUPPORTED_LANGUAGES, index=lang_idx)

    submit_lesson = st.form_submit_button("🚀 Generate AI Lesson", type="primary", use_container_width=True)

    if submit_lesson:
        if not target_topic.strip():
            st.error("Please enter an academic topic.")
        else:
            with st.spinner(f"🧠 Crafting comprehensive lesson for **{target_topic.strip()}**..."):
                lesson_text = generate_educational_content(
                    user_id=user_id,
                    topic=target_topic.strip(),
                    skill_level=target_skill,
                    language=target_lang
                )
                st.session_state["active_lesson_topic"] = target_topic.strip()
                st.session_state["active_lesson_content"] = lesson_text
                st.success("🎉 Lesson generated! (+15 XP)")

if "active_lesson_content" in st.session_state:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="eg-card">
        {st.session_state['active_lesson_content']}
    </div>
    """, unsafe_allow_html=True)

    col_d1, col_d2, col_d3 = st.columns([1, 1, 2])
    with col_d1:
        st.download_button(
            label="📥 Export as Markdown",
            data=st.session_state["active_lesson_content"],
            file_name=f"{st.session_state.get('active_lesson_topic', 'lesson')}.md",
            mime="text/markdown",
            use_container_width=True
        )
    with col_d2:
        if st.button("✍️ Test with AI Quiz", type="primary", use_container_width=True):
            st.switch_page("pages/8_Quiz.py")
    with col_d3:
        if st.button("🤖 Ask AI Tutor Questions on This Lesson", use_container_width=True):
            st.switch_page("pages/11_AI_Chatbot.py")
