"""
EduGenie AI - Progress Tracking & Performance Analytics
"""

import streamlit as st
import plotly.graph_objects as go
from config.config import APP_NAME
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from dashboard.analytics import get_student_dashboard_metrics
from dashboard.charts import (
    create_roadmap_progress_donut,
    create_quiz_performance_trend_chart,
    create_activity_breakdown_chart
)
from database.database import get_quiz_results, get_study_plans, get_user_summaries, get_flashcards
from learning.resources import get_recommended_resources

st.set_page_config(
    page_title=f"Progress Analytics - {APP_NAME}",
    page_icon="📈",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]
metrics = get_student_dashboard_metrics(user_id)

render_hero_banner(
    title="Academic Progress & Performance Analytics",
    subtitle="Deep-dive into your topic completion rates, quiz score trends, study hours, and personalized recommendations.",
    icon="📈"
)

# Stat Cards
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Roadmap Mastery</div>
        <div class="eg-stat-value">{metrics['roadmap_progress_pct']}%</div>
        <div class="eg-stat-desc">{metrics['completed_subtopics']} of {metrics['total_subtopics']} Topics Done</div>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Average Quiz Score</div>
        <div class="eg-stat-value">{metrics['avg_quiz_score']}%</div>
        <div class="eg-stat-desc">Top Score: {metrics['highest_quiz_score']}%</div>
    </div>
    """, unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Study Tasks Done</div>
        <div class="eg-stat-value">{metrics['completed_tasks']}</div>
        <div class="eg-stat-desc">{metrics['pending_tasks']} Pending Tasks</div>
    </div>
    """, unsafe_allow_html=True)
with c4:
    st.markdown(f"""
    <div class="eg-stat-card">
        <div class="eg-stat-label">Total Experience</div>
        <div class="eg-stat-value">{metrics['total_xp']:,} XP</div>
        <div class="eg-stat-desc">🔥 {metrics['streak_days']} Day Streak</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab_analytics, tab_recs, tab_history = st.tabs(["📊 Visual Analytics", "💡 AI Recommendations", "📜 Activity Log"])

with tab_analytics:
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.markdown("### 🎯 Syllabus Mastery Donut")
        st.plotly_chart(
            create_roadmap_progress_donut(metrics["completed_subtopics"], metrics["total_subtopics"]),
            use_container_width=True
        )

    with col_g2:
        st.markdown("### 📊 Learning Engagement")
        st.plotly_chart(
            create_activity_breakdown_chart(metrics),
            use_container_width=True
        )

    st.markdown("### 📈 Quiz Performance Trend")
    st.plotly_chart(
        create_quiz_performance_trend_chart(metrics["recent_quizzes"]),
        use_container_width=True
    )

with tab_recs:
    st.markdown("### 🎯 Personalized Academic Advisory")
    course_name = user.get("current_course") or "Artificial Intelligence"
    topic_name = user.get("current_topic") or "Supervised Learning"

    with st.spinner("Analyzing your learning patterns and quiz history..."):
        recs = get_recommended_resources(
            course=course_name,
            topic=topic_name,
            skill_level=user.get("skill_level", "Beginner"),
            quiz_average=metrics["avg_quiz_score"],
            completed_count=metrics["completed_subtopics"]
        )

    st.markdown(f"""
    <div class="eg-card" style="border-left: 4px solid #6366F1;">
        <h4 style="margin:0 0 6px 0; color:#A5B4FC;">Recommended Next Step</h4>
        <p style="font-size:15px; color:#F8FAFC; margin:0;">{recs.get('recommended_next_action')}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### 🔑 Targeted Focus Areas")
    for fa in recs.get("focus_areas", []):
        st.markdown(f"- 🎯 **{fa}**")

    st.markdown("#### 📚 Curated Free Learning Resources")
    for res in recs.get("resources", []):
        st.markdown(f"""
        <div class="eg-card">
            <div style="font-weight:700; color:#F8FAFC;">{res.get('title')} <span class="eg-chip eg-chip-primary">{res.get('type')}</span></div>
            <div style="font-size:13px; color:#94A3B8; margin:4px 0 8px 0;">{res.get('description')}</div>
            <a href="{res.get('url')}" target="_blank" style="color:#06B6D4; font-size:13px; text-decoration:none; font-weight:600;">🔗 Open Resource ↗</a>
        </div>
        """, unsafe_allow_html=True)

    if recs.get("study_tip"):
        st.info(f"💡 **High-Impact Study Tip:** {recs.get('study_tip')}")

with tab_history:
    st.markdown("### 📋 Activity History")
    q_results = get_quiz_results(user_id)
    plans = get_study_plans(user_id)
    sums = get_user_summaries(user_id)
    fcs = get_flashcards(user_id)

    st.markdown(f"- **Total Quizzes Taken:** {len(q_results)}")
    st.markdown(f"- **Total Study Tasks Scheduled:** {len(plans)}")
    st.markdown(f"- **Total Notes Summaries Created:** {len(sums)}")
    st.markdown(f"- **Total Flashcards Generated:** {len(fcs)}")
