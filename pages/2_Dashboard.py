"""
EduGenie AI - Student Command Center & Dashboard
"""

import streamlit as st
from config.config import APP_NAME, APP_SUBTITLE
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, get_current_user_id, refresh_current_user
from dashboard.analytics import get_student_dashboard_metrics
from dashboard.charts import (
    create_roadmap_progress_donut,
    create_quiz_performance_trend_chart,
    create_activity_breakdown_chart
)
from dashboard.gamification import render_gamification_header, render_badges_grid
from database.database import get_latest_roadmap

st.set_page_config(
    page_title=f"Student Dashboard - {APP_NAME}",
    page_icon="📊",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]
metrics = get_student_dashboard_metrics(user_id)

render_hero_banner(
    title=f"Welcome back, {user.get('name', 'Student')}!",
    subtitle="Here is an overview of your active learning roadmaps, quiz mastery, and academic milestones.",
    icon="🎓"
)

# Top Gamification Bar
render_gamification_header({
    "total_xp": metrics["total_xp"],
    "level": metrics["level"],
    "streak_days": metrics["streak_days"]
})

st.markdown("<br>", unsafe_allow_html=True)

# KPI Cards Row
kpi_c1, kpi_c2, kpi_c3, kpi_c4 = st.columns(4)
with kpi_c1:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Active Course</div>
        <div class="eg-stat-value" style="font-size: 18px; line-height: 1.3;">{user.get('current_course') or 'No Course Selected'}</div>
        <div class="eg-stat-desc">🎯 {user.get('current_topic') or 'Choose a topic to begin'}</div>
    </div>
    """, unsafe_allow_html=True)

with kpi_c2:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Roadmap Completion</div>
        <div class="eg-stat-value">{metrics['roadmap_progress_pct']}%</div>
        <div class="eg-stat-desc">✅ {metrics['completed_subtopics']} of {metrics['total_subtopics']} subtopics mastered</div>
    </div>
    """, unsafe_allow_html=True)

with kpi_c3:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Quiz Average</div>
        <div class="eg-stat-value">{metrics['avg_quiz_score']}%</div>
        <div class="eg-stat-desc">📝 {metrics['total_quizzes']} total quizzes evaluated</div>
    </div>
    """, unsafe_allow_html=True)

with kpi_c4:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Unlocked Badges</div>
        <div class="eg-stat-value">{metrics['badges_count']} / 6</div>
        <div class="eg-stat-desc">🏆 {metrics['level_title']}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main Grid: Roadmap Summary & Charts
col_left, col_right = st.columns([3, 2])

with col_left:
    st.markdown("### 🗺️ Current Learning Roadmap")
    latest_rm = metrics.get("latest_roadmap")
    if latest_rm and latest_rm.get("roadmap_data"):
        rm_data = latest_rm["roadmap_data"]
        st.markdown(f"""
        <div class="eg-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <h4 style="margin:0; color:#F8FAFC;">{latest_rm['course']}</h4>
                    <div style="font-size:13px; color:#94A3B8; margin-top:4px;"><b>Topic:</b> {latest_rm['topic']} &nbsp;|&nbsp; <b>Level:</b> {latest_rm['skill_level']} &nbsp;|&nbsp; <b>Duration:</b> {latest_rm['duration_weeks']} Weeks ({latest_rm['hours_per_week']}h/week)</div>
                </div>
                <div style="font-size: 24px; font-weight: 700; color: #06B6D4;">
                    {metrics['roadmap_progress_pct']}%
                </div>
            </div>
            <p style="font-size:13px; color:#CBD5E1; margin-top:12px; margin-bottom:12px;">{rm_data.get('summary', 'Personalized step-by-step academic journey.')}</p>
        </div>
        """, unsafe_allow_html=True)

        col_b1, col_b2, col_b3 = st.columns(3)
        with col_b1:
            if st.button("📖 View Full Roadmap", type="primary", use_container_width=True):
                st.switch_page("pages/5_Learning_Roadmap.py")
        with col_b2:
            if st.button("📅 Check Study Schedule", use_container_width=True):
                st.switch_page("pages/6_Study_Planner.py")
        with col_b3:
            if st.button("💡 Study AI Lesson", use_container_width=True):
                st.switch_page("pages/7_AI_Content.py")
    else:
        st.info("💡 You haven't generated a personalized learning roadmap yet! Choose a course and topic to get started.")
        if st.button("🚀 Explore Courses & Create Roadmap", type="primary"):
            st.switch_page("pages/4_Course_Selection.py")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📈 Quiz Performance History")
    st.plotly_chart(create_quiz_performance_trend_chart(metrics["recent_quizzes"]), use_container_width=True)

with col_right:
    st.markdown("### 🎯 Roadmap Progress")
    st.plotly_chart(
        create_roadmap_progress_donut(metrics["completed_subtopics"], metrics["total_subtopics"]),
        use_container_width=True
    )

    st.markdown("### 📊 Learning Activity Breakdown")
    st.plotly_chart(
        create_activity_breakdown_chart(metrics),
        use_container_width=True
    )

st.markdown("---")

# Quick Actions & Recommended Next Activity
col_act1, col_act2 = st.columns([1, 1])

with col_act1:
    st.markdown("### ⚡ Quick Study Actions")
    qcol1, qcol2 = st.columns(2)
    with qcol1:
        if st.button("🤖 Ask AI Tutor", use_container_width=True):
            st.switch_page("pages/11_AI_Chatbot.py")
        if st.button("🗂️ Review Flashcards", use_container_width=True):
            st.switch_page("pages/13_Flashcard_Generator.py")
    with qcol2:
        if st.button("📄 Summarize Lecture Notes", use_container_width=True):
            st.switch_page("pages/12_Notes_Summarizer.py")
        if st.button("✍️ Take AI Practice Quiz", use_container_width=True):
            st.switch_page("pages/8_Quiz.py")

with col_act2:
    st.markdown("### 💡 Recommended Next Activity")
    if not latest_rm:
        st.markdown("""
        <div class="eg-card" style="border-left: 4px solid #6366F1;">
            <b>Select Your Course:</b> Head to Course Selection to define your academic goals and create a week-by-week curriculum.
        </div>
        """, unsafe_allow_html=True)
    elif metrics["total_quizzes"] == 0:
        st.markdown(f"""
        <div class="eg-card" style="border-left: 4px solid #10B981;">
            <b>Test Your Knowledge:</b> Take your first quiz in <b>{user.get('current_topic') or 'your topic'}</b> to benchmark your baseline score and earn bonus XP!
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="eg-card" style="border-left: 4px solid #06B6D4;">
            <b>Keep Momentum:</b> Dive into Week {(metrics['completed_subtopics'] // 3) + 1} topics for <b>{user.get('current_course')}</b> or generate flashcards to reinforce retention.
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("### 🏆 Your Academic Badges")
render_badges_grid(metrics["badges_list"])
