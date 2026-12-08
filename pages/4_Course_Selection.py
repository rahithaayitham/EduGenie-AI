"""
EduGenie AI - Course & Topic Explorer
"""

import streamlit as st
from config.config import APP_NAME, COURSE_CATALOG, SKILL_LEVELS, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import update_user_profile

st.set_page_config(
    page_title=f"Course Selection - {APP_NAME}",
    page_icon="📚",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="Academic Course & Topic Explorer",
    subtitle="Select an academic curriculum domain or enter custom subjects to tailor your AI learning journey.",
    icon="📚"
)

tab_catalog, tab_custom = st.tabs(["🏛️ Curated Academic Catalog", "✏️ Custom Course / Research Topic"])

with tab_catalog:
    st.markdown("### Browse Specialized Disciplines")

    selected_category = st.selectbox(
        "Choose Academic Domain:",
        options=list(COURSE_CATALOG.keys()),
        index=0
    )

    topics = COURSE_CATALOG[selected_category]

    st.markdown(f"#### Available Modules in **{selected_category}**")

    cols = st.columns(2)
    for idx, topic in enumerate(topics):
        col = cols[idx % 2]
        with col:
            with st.container():
                st.markdown(f"""
                <div class="eg-card" style="margin-bottom: 12px; min-height: 110px;">
                    <div style="font-weight: 700; font-size: 16px; color: #F8FAFC;">{topic}</div>
                    <div style="margin-top: 6px;">
                        <span class="eg-chip eg-chip-primary">Core Module</span>
                        <span class="eg-chip eg-chip-success">AI-Supported</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"🎯 Enroll & Plan: {topic}", key=f"btn_topic_{idx}", use_container_width=True):
                    update_user_profile(
                        user_id=user_id,
                        name=user["name"],
                        skill_level=user.get("skill_level", "Beginner"),
                        preferred_language=user.get("preferred_language", "English"),
                        current_course=selected_category,
                        current_topic=topic
                    )
                    st.session_state["selected_course"] = selected_category
                    st.session_state["selected_topic"] = topic
                    st.success(f"Selected **{topic}**! Redirecting to Learning Roadmap...")
                    st.switch_page("pages/5_Learning_Roadmap.py")

with tab_custom:
    st.markdown("### Define Your Own Curriculum")
    st.markdown("Have a unique diploma syllabus, university course, or research topic? Enter it below:")

    with st.form("custom_course_form"):
        custom_course = st.text_input("Course Name / Field of Study", placeholder="e.g., Quantum Computing & Qiskit")
        custom_topic = st.text_input("Specific Topic / Exam Unit", placeholder="e.g., Variational Quantum Eigensolver")
        custom_skill = st.selectbox("Your Current Skill Level", options=SKILL_LEVELS)
        custom_lang = st.selectbox("Preferred Study Language", options=SUPPORTED_LANGUAGES)

        submit_custom = st.form_submit_button("🚀 Set as Active Topic & Generate Roadmap", type="primary")
        if submit_custom:
            if not custom_course.strip() or not custom_topic.strip():
                st.error("Please provide both Course Name and Specific Topic.")
            else:
                update_user_profile(
                    user_id=user_id,
                    name=user["name"],
                    skill_level=custom_skill,
                    preferred_language=custom_lang,
                    current_course=custom_course.strip(),
                    current_topic=custom_topic.strip()
                )
                st.session_state["selected_course"] = custom_course.strip()
                st.session_state["selected_topic"] = custom_topic.strip()
                st.success(f"Enrolled in **{custom_topic.strip()}**! Proceeding to Roadmap generator...")
                st.switch_page("pages/5_Learning_Roadmap.py")
