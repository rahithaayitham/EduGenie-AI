"""
EduGenie AI - Personalized Learning Roadmap
"""

import streamlit as st
import json
from config.config import APP_NAME, COURSE_CATALOG, SKILL_LEVELS, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import (
    save_roadmap, get_latest_roadmap, get_all_roadmaps, toggle_roadmap_subtopic, get_gamification
)
from learning.roadmap import calculate_roadmap_stats, build_fallback_roadmap

st.set_page_config(
    page_title=f"Learning Roadmap - {APP_NAME}",
    page_icon="🗺️",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="Personalized Academic Roadmap",
    subtitle="A structured, milestone-driven curriculum tailored to your background, target weeks, and weekly availability.",
    icon="🗺️"
)

tab_view, tab_generate, tab_history = st.tabs(["📌 Active Roadmap", "⚡ Generate New Roadmap", "📜 Roadmap Archive"])

with tab_generate:
    st.markdown("### Configure Learning Parameters")
    st.markdown("Specify your target course, timeline, and available hours to generate a customized week-by-week plan.")

    with st.form("generate_roadmap_form"):
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            prefill_course = user.get("current_course") or list(COURSE_CATALOG.keys())[0]
            course_name = st.text_input("Course / Field of Study", value=prefill_course)

            prefill_topic = user.get("current_topic") or "Introduction to Machine Learning"
            topic_name = st.text_input("Core Topic / Subject Focus", value=prefill_topic)

            skill_idx = SKILL_LEVELS.index(user.get("skill_level", "Beginner")) if user.get("skill_level") in SKILL_LEVELS else 0
            skill_level = st.selectbox("Current Skill Level", options=SKILL_LEVELS, index=skill_idx)

        with col_c2:
            duration_weeks = st.slider("Target Duration (Weeks)", min_value=1, max_value=12, value=4)
            hours_per_week = st.slider("Study Commitment (Hours / Week)", min_value=1, max_value=40, value=6)

            lang_idx = SUPPORTED_LANGUAGES.index(user.get("preferred_language", "English")) if user.get("preferred_language") in SUPPORTED_LANGUAGES else 0
            study_language = st.selectbox("Curriculum Language", options=SUPPORTED_LANGUAGES, index=lang_idx)

        submit_btn = st.form_submit_button("🚀 Generate Personalized Roadmap", type="primary", use_container_width=True)

        if submit_btn:
            if not course_name.strip() or not topic_name.strip():
                st.error("Please enter both Course and Topic.")
            else:
                with st.spinner("🧠 Designing your personalized academic curriculum..."):
                    # Call Centralized AI Roadmap Service if configured, otherwise fallback
                    try:
                        from ai.roadmap import generate_ai_roadmap
                        roadmap_dict = generate_ai_roadmap(
                            course=course_name.strip(),
                            topic=topic_name.strip(),
                            skill_level=skill_level,
                            duration_weeks=duration_weeks,
                            hours_per_week=hours_per_week,
                            language=study_language
                        )
                    except Exception as e:
                        st.warning(f"Note: Using intelligent offline curriculum engine ({str(e)})")
                        roadmap_dict = build_fallback_roadmap(
                            course=course_name.strip(),
                            topic=topic_name.strip(),
                            skill_level=skill_level,
                            duration_weeks=duration_weeks,
                            hours_per_week=hours_per_week,
                            language=study_language
                        )

                    rm_id = save_roadmap(
                        user_id=user_id,
                        course=course_name.strip(),
                        topic=topic_name.strip(),
                        skill_level=skill_level,
                        duration_weeks=duration_weeks,
                        hours_per_week=hours_per_week,
                        language=study_language,
                        roadmap_dict=roadmap_dict
                    )
                    st.success("🎉 Personalized Roadmap generated and saved to your profile!")
                    st.rerun()

with tab_view:
    latest_rm = get_latest_roadmap(user_id)
    if not latest_rm or not latest_rm.get("roadmap_data"):
        st.info("💡 You do not have an active roadmap yet. Switch to the **'Generate New Roadmap'** tab to create one!")
    else:
        rm_data = latest_rm["roadmap_data"]
        completed_topics = latest_rm.get("completed_topics_list", [])
        stats = calculate_roadmap_stats(rm_data, completed_topics)

        # Overview Header Card
        st.markdown(f"""
        <div class="eg-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                <div>
                    <h3 style="margin:0 0 6px 0; color:#F8FAFC;">{latest_rm['course']}</h3>
                    <div style="font-size:15px; color:#A5B4FC; font-weight:600;">🎯 {latest_rm['topic']}</div>
                    <div style="margin-top: 10px;">
                        <span class="eg-chip eg-chip-primary">Level: {latest_rm['skill_level']}</span>
                        <span class="eg-chip eg-chip-success">{latest_rm['duration_weeks']} Weeks</span>
                        <span class="eg-chip eg-chip-warning">{latest_rm['hours_per_week']} Hours/Week</span>
                        <span class="eg-chip eg-chip-primary">🌐 {latest_rm['language']}</span>
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:32px; font-weight:800; color:#06B6D4;">{stats['completion_percentage']}%</div>
                    <div style="font-size:12px; color:#94A3B8;">{stats['completed_subtopics_count']} / {stats['total_subtopics']} Subtopics Done</div>
                </div>
            </div>
            <p style="font-size:14px; color:#CBD5E1; margin-top:14px; margin-bottom:0;">{rm_data.get('summary', '')}</p>
        </div>
        """, unsafe_allow_html=True)

        st.progress(stats['completion_percentage'] / 100.0)
        st.markdown("<br>", unsafe_allow_html=True)

        # Render Each Week
        weeks = rm_data.get("weeks", [])
        for week in weeks:
            w_num = week.get("week_number", 1)
            w_title = week.get("title", f"Week {w_num}")
            w_hours = week.get("estimated_hours", latest_rm['hours_per_week'])
            subtopics = week.get("subtopics", [])
            resources = week.get("learning_resources", [])
            practice = week.get("practice_task", "")

            # Count completed in this week
            week_done = sum(1 for s in subtopics if s in completed_topics)
            week_all_done = (week_done == len(subtopics) and len(subtopics) > 0)

            expander_title = f"{'✅ ' if week_all_done else '📖 '} {w_title} ({week_done}/{len(subtopics)} Completed • {w_hours}h)"

            with st.expander(expander_title, expanded=(not week_all_done)):
                st.markdown("#### 🎯 Core Subtopics")
                for s_idx, sub in enumerate(subtopics):
                    is_checked = sub in completed_topics
                    chk = st.checkbox(
                        label=sub,
                        value=is_checked,
                        key=f"chk_rm_{latest_rm['id']}_{w_num}_{s_idx}"
                    )
                    if chk != is_checked:
                        toggle_roadmap_subtopic(latest_rm["id"], user_id, sub)
                        st.rerun()

                st.markdown("#### 📚 Recommended Learning Resources")
                for r in resources:
                    st.markdown(f"- 🔗 {r}")

                if practice:
                    st.markdown("#### 🔬 Practice Milestone")
                    st.info(f"🛠️ **Task:** {practice}")

        st.markdown("<br>", unsafe_allow_html=True)
        col_act1, col_act2 = st.columns(2)
        with col_act1:
            if st.button("📅 Schedule Study Sessions for This Roadmap", type="primary", use_container_width=True):
                st.switch_page("pages/6_Study_Planner.py")
        with col_act2:
            if st.button("✍️ Test Understanding with AI Quiz", use_container_width=True):
                st.switch_page("pages/8_Quiz.py")

with tab_history:
    st.markdown("### Past Learning Roadmaps")
    all_rms = get_all_roadmaps(user_id)
    if not all_rms:
        st.info("No archived roadmaps found.")
    else:
        for rm in all_rms:
            with st.container():
                st.markdown(f"""
                <div class="eg-card">
                    <h4>{rm['course']} – {rm['topic']}</h4>
                    <p style="font-size:12px; color:#94A3B8; margin:0;">
                        <b>Level:</b> {rm['skill_level']} &nbsp;|&nbsp;
                        <b>Duration:</b> {rm['duration_weeks']} Weeks &nbsp;|&nbsp;
                        <b>Created:</b> {rm['created_at'][:10]}
                    </p>
                </div>
                """, unsafe_allow_html=True)
