"""
EduGenie AI - AI Academic Quiz Portal & Evaluation
"""

import streamlit as st
import time
from config.config import APP_NAME, QUIZ_DIFFICULTIES, SUPPORTED_LANGUAGES
from config.ui import apply_custom_styles, render_hero_banner, render_sidebar_brand
from authentication.auth import require_auth, get_current_user, refresh_current_user
from database.database import get_quiz_results, get_latest_roadmap
from quiz.quiz_manager import start_new_quiz_session
from quiz.evaluator import evaluate_quiz_submission, record_quiz_completion

st.set_page_config(
    page_title=f"AI Quiz Portal - {APP_NAME}",
    page_icon="✍️",
    layout="wide"
)

apply_custom_styles()
render_sidebar_brand()
require_auth()

user = refresh_current_user() or get_current_user()
user_id = user["id"]

render_hero_banner(
    title="AI Academic Quiz & Self-Assessment",
    subtitle="Generate custom adaptive multiple-choice quizzes, test conceptual mastery, and earn bonus XP.",
    icon="✍️"
)

tab_take, tab_history = st.tabs(["📝 Take AI Quiz", "📜 Past Quiz Attempts"])

with tab_take:
    latest_rm = get_latest_roadmap(user_id)
    default_topic = user.get("current_topic") or (latest_rm["topic"] if latest_rm else "Supervised Learning Fundamentals")

    # If no active quiz session, show config form
    if "active_quiz_questions" not in st.session_state:
        st.markdown("### Configure Your Quiz Parameters")
        with st.form("quiz_config_form"):
            col1, col2 = st.columns(2)
            with col1:
                quiz_topic = st.text_input("Quiz Topic / Subject", value=default_topic)
                num_q = st.slider("Number of Questions", min_value=3, max_value=10, value=5)
            with col2:
                quiz_diff = st.selectbox("Difficulty Level", options=QUIZ_DIFFICULTIES, index=1)
                lang_idx = SUPPORTED_LANGUAGES.index(user.get("preferred_language", "English")) if user.get("preferred_language") in SUPPORTED_LANGUAGES else 0
                quiz_lang = st.selectbox("Language", options=SUPPORTED_LANGUAGES, index=lang_idx)

            start_quiz_btn = st.form_submit_button("🚀 Generate & Start Quiz", type="primary", use_container_width=True)

            if start_quiz_btn:
                if not quiz_topic.strip():
                    st.error("Please provide a topic for the quiz.")
                else:
                    with st.spinner("🧠 Generating tailored academic MCQs with EduGenie AI..."):
                        questions = start_new_quiz_session(
                            topic=quiz_topic.strip(),
                            difficulty=quiz_diff,
                            num_questions=num_q,
                            language=quiz_lang
                        )
                        st.session_state["active_quiz_questions"] = questions
                        st.session_state["active_quiz_topic"] = quiz_topic.strip()
                        st.session_state["active_quiz_difficulty"] = quiz_diff
                        st.session_state["active_quiz_start_time"] = time.time()
                        st.session_state["quiz_submitted"] = False
                        st.session_state["quiz_results_data"] = None
                        st.rerun()

    # If quiz is active and NOT submitted
    elif not st.session_state.get("quiz_submitted", False):
        questions = st.session_state["active_quiz_questions"]
        q_topic = st.session_state["active_quiz_topic"]
        q_diff = st.session_state["active_quiz_difficulty"]

        st.markdown(f"""
        <div class="eg-card" style="border-left: 4px solid #6366F1;">
            <b>Active Quiz:</b> {q_topic} &nbsp;|&nbsp;
            <b>Difficulty:</b> {q_diff} &nbsp;|&nbsp;
            <b>Questions:</b> {len(questions)}
        </div>
        """, unsafe_allow_html=True)

        with st.form("quiz_submission_form"):
            user_selections = {}
            for i, q in enumerate(questions):
                st.markdown(f"#### Q{i+1}. {q['question']}")
                # Add default None index placeholder
                selected_opt = st.radio(
                    label=f"Options for Q{i+1}",
                    options=q["options"],
                    key=f"q_radio_{i}",
                    label_visibility="collapsed"
                )
                user_selections[i] = selected_opt
                st.markdown("<br>", unsafe_allow_html=True)

            col_sub1, col_sub2 = st.columns([1, 4])
            with col_sub1:
                submit_quiz = st.form_submit_button("🏁 Submit Answers", type="primary", use_container_width=True)

            if submit_quiz:
                time_taken = int(time.time() - st.session_state.get("active_quiz_start_time", time.time()))
                eval_res = evaluate_quiz_submission(questions, user_selections)
                record_quiz_completion(
                    user_id=user_id,
                    topic=q_topic,
                    difficulty=q_diff,
                    eval_result=eval_res,
                    time_taken_seconds=time_taken
                )
                st.session_state["quiz_submitted"] = True
                st.session_state["quiz_results_data"] = eval_res
                st.session_state["quiz_time_taken"] = time_taken
                st.rerun()

    # If quiz is submitted: Display immediate feedback
    else:
        results = st.session_state["quiz_results_data"]
        q_topic = st.session_state["active_quiz_topic"]
        time_taken = st.session_state.get("quiz_time_taken", 0)

        score_color = "#10B981" if results["percentage"] >= 80 else "#F59E0B" if results["percentage"] >= 50 else "#EF4444"

        st.markdown(f"""
        <div class="eg-card" style="text-align:center; border: 2px solid {score_color};">
            <h2 style="margin:0; color:{score_color}; font-size:36px;">{results['percentage']}%</h2>
            <div style="font-size:18px; font-weight:700; color:#F8FAFC; margin-top:6px;">
                You scored {results['score']} out of {results['total_questions']}
            </div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">
                Topic: <b>{q_topic}</b> &nbsp;•&nbsp; Time: <b>{time_taken}s</b> &nbsp;•&nbsp; XP Awarded!
            </div>
        </div>
        """, unsafe_allow_html=True)

        if results["percentage"] == 100:
            st.balloons()
            st.success("🌟 **PERFECT SCORE!** You earned +130 XP and mastery bonus!")
        elif results["percentage"] >= 80:
            st.success("🎉 **EXCELLENT PERFORMANCE!** High score bonus +80 XP awarded.")
        else:
            st.info("💡 Good effort! Review the detailed explanations below to reinforce missed concepts.")

        st.markdown("### 📋 Question-by-Question Detailed Feedback")
        for item in results["feedback_details"]:
            is_cor = item["is_correct"]
            icon = "✅" if is_cor else "❌"
            card_border = "#10B981" if is_cor else "#EF4444"

            st.markdown(f"""
            <div class="eg-card" style="border-left: 4px solid {card_border}; margin-bottom: 12px;">
                <div style="font-weight:700; font-size:16px; color:#F8FAFC;">
                    {icon} Q{item['question_index']}. {item['question_text']}
                </div>
                <div style="font-size:14px; margin-top:8px;">
                    <span style="color:#94A3B8;">Your Answer:</span> <b style="color:{'#10B981' if is_cor else '#EF4444'};">{item['user_choice']}</b><br>
                    <span style="color:#94A3B8;">Correct Answer:</span> <b style="color:#10B981;">{item['correct_choice']}</b>
                </div>
                <div style="font-size:13px; color:#CBD5E1; background:rgba(0,0,0,0.25); padding:8px 12px; border-radius:8px; margin-top:8px;">
                    💡 <b>Explanation:</b> {item['explanation']}
                </div>
            </div>
            """, unsafe_allow_html=True)

        if st.button("🔄 Retake or Take Another Quiz", type="primary"):
            del st.session_state["active_quiz_questions"]
            st.session_state["quiz_submitted"] = False
            st.session_state["quiz_results_data"] = None
            st.rerun()

with tab_history:
    st.markdown("### 📊 Quiz History & Performance Log")
    attempts = get_quiz_results(user_id)

    if not attempts:
        st.info("No quiz attempts recorded yet.")
    else:
        for att in attempts:
            pct = att["percentage"]
            color = "#10B981" if pct >= 80 else "#F59E0B" if pct >= 50 else "#EF4444"
            st.markdown(f"""
            <div class="eg-card" style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <h4 style="margin:0; color:#F8FAFC;">{att['topic']}</h4>
                    <div style="font-size:12px; color:#94A3B8; margin-top:4px;">
                        Difficulty: <b>{att['difficulty']}</b> &nbsp;|&nbsp;
                        Taken: <b>{att['taken_at'][:10]}</b> &nbsp;|&nbsp;
                        Time: <b>{att['time_taken_seconds']}s</b>
                    </div>
                </div>
                <div style="font-size:24px; font-weight:800; color:{color};">
                    {att['score']}/{att['total_questions']} ({pct}%)
                </div>
            </div>
            """, unsafe_allow_html=True)
