"""
EduGenie AI - Dynamic Study Planner & Timetable
"""

import streamlit as st
from datetime import date, timedelta
from config.config import APP_NAME
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import (
    get_study_plans, add_study_task, update_study_task_status, delete_study_task, get_latest_roadmap
)
from learning.study_planner import generate_study_schedule, DAY_NAMES

st.set_page_config(
    page_title=f"Study Planner - {APP_NAME}",
    page_icon="📅",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="Intelligent Study Planner & Timetable",
    subtitle="Structure your revision sessions, allocate daily study blocks, and meet your academic deadlines.",
    icon="📅"
)

tab_schedule, tab_auto, tab_add = st.tabs(["📋 Active Study Checklist", "⚡ Auto-Generate Schedule", "➕ Add Custom Task"])

with tab_auto:
    st.markdown("### Auto-Generate Study Timetable")
    st.markdown("Specify your target subject, preferred study days, and upcoming exam date:")

    latest_rm = get_latest_roadmap(user_id)
    default_topic = user.get("current_topic") or (latest_rm["topic"] if latest_rm else "Machine Learning Fundamentals")

    with st.form("auto_schedule_form"):
        col1, col2 = st.columns(2)
        with col1:
            plan_topic = st.text_input("Study Subject / Topic", value=default_topic)
            plan_hours = st.slider("Weekly Target Study Hours", min_value=2, max_value=35, value=6)
            start_d = st.date_input("Start Date", value=date.today())

        with col2:
            exam_d = st.date_input("Target Exam / Deadline Date", value=date.today() + timedelta(days=28))
            study_days = st.multiselect(
                "Preferred Study Days",
                options=DAY_NAMES,
                default=["Monday", "Wednesday", "Friday", "Saturday"]
            )

        submit_plan = st.form_submit_button("🚀 Generate Calendar Schedule", type="primary", use_container_width=True)

        if submit_plan:
            if not plan_topic.strip():
                st.error("Please provide a study topic.")
            elif not study_days:
                st.error("Please choose at least one preferred study day.")
            elif exam_d <= start_d:
                st.error("Exam date must be after start date.")
            else:
                task_ids = generate_study_schedule(
                    user_id=user_id,
                    topic=plan_topic.strip(),
                    hours_per_week=plan_hours,
                    selected_days=study_days,
                    exam_date=exam_d,
                    start_date=start_d
                )
                st.success(f"🎉 Generated {len(task_ids)} structured study sessions on your schedule!")
                st.rerun()

with tab_add:
    st.markdown("### Add Individual Study Task")
    with st.form("manual_task_form"):
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            m_topic = st.text_input("Topic / Subject", value=user.get("current_topic") or "General Studies")
            m_date = st.date_input("Scheduled Date", value=date.today())
        with col_m2:
            m_task = st.text_input("Task Description", placeholder="e.g., Complete Chapter 3 exercises & review formulas")
            m_mins = st.number_input("Estimated Minutes", min_value=10, max_value=240, value=45, step=15)

        submit_manual = st.form_submit_button("➕ Add to Checklist", type="primary")
        if submit_manual:
            if not m_task.strip():
                st.error("Task description cannot be empty.")
            else:
                add_study_task(
                    user_id=user_id,
                    topic=m_topic.strip(),
                    date_str=m_date.strftime("%Y-%m-%d"),
                    task=m_task.strip(),
                    estimated_minutes=int(m_mins)
                )
                st.success("Task added to your study schedule!")
                st.rerun()

with tab_schedule:
    st.markdown("### Your Scheduled Study Sessions")
    plans = get_study_plans(user_id)

    if not plans:
        st.info("No study tasks scheduled yet. Switch to the **'Auto-Generate Schedule'** tab to create your timetable!")
    else:
        total = len(plans)
        completed = sum(1 for p in plans if p["status"] == "Completed")
        pct = round((completed / total * 100) if total > 0 else 0, 1)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Total Study Tasks", total)
        with c2:
            st.metric("Completed Tasks", completed, f"+{completed * 15} XP Earned")
        with c3:
            st.metric("Completion Rate", f"{pct}%")

        st.progress(pct / 100.0)
        st.markdown("<br>", unsafe_allow_html=True)

        # Group by Date
        dates_sorted = sorted(list(set(p["date"] for p in plans)))
        for d in dates_sorted:
            d_tasks = [p for p in plans if p["date"] == d]
            st.markdown(f"#### 🗓️ {d}")

            for t in d_tasks:
                t_id = t["id"]
                is_done = (t["status"] == "Completed")

                col_chk, col_txt, col_del = st.columns([1, 10, 1])
                with col_chk:
                    chk = st.checkbox(
                        label="Done",
                        value=is_done,
                        key=f"task_chk_{t_id}",
                        label_visibility="collapsed"
                    )
                    if chk != is_done:
                        new_status = "Completed" if chk else "Pending"
                        update_study_task_status(t_id, user_id, new_status)
                        st.rerun()

                with col_txt:
                    text_style = "text-decoration: line-through; color: #64748B;" if is_done else "color: #F8FAFC; font-weight: 500;"
                    st.markdown(f"""
                    <div style="{text_style} font-size: 14px; padding: 4px 0;">
                        <b>[{t['topic']}]</b> {t['task']} &nbsp;
                        <span style="font-size: 11px; color: #94A3B8;">({t['estimated_minutes']} mins)</span>
                    </div>
                    """, unsafe_allow_html=True)

                with col_del:
                    if st.button("🗑️", key=f"del_task_{t_id}", help="Delete task"):
                        delete_study_task(t_id, user_id)
                        st.rerun()

            st.markdown("---")
